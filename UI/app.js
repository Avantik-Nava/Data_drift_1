// ============================================
// GLOBAL STATE
// ============================================
let appState = {
    refFiles: [],
    prodFiles: [],
    analysisResults: null,
    isLoading: false,
    uploadMode: 'single'
};

// ============================================
// TAB SWITCHING
// ============================================
function switchTab(tabName) {

    document.querySelectorAll('.tab-content').forEach(tab => {
        tab.classList.remove('active');
    });

    document.querySelectorAll('.nav-btn').forEach(btn => {
        btn.classList.remove('active');
    });

    document.getElementById(tabName).classList.add('active');

    event.target.closest('.nav-btn').classList.add('active');

    if (tabName === 'visualization' && appState.analysisResults) {
        setTimeout(loadVisualization, 300);
    }

    if (tabName === 'statistics' && appState.analysisResults) {
        setTimeout(loadStatisticsCharts, 300);
    }
}

// ============================================
// INIT
// ============================================
document.addEventListener('DOMContentLoaded', () => {

    console.log("🚀 YOLOX Drift Dashboard Loaded");

    initFileUploads();

    initHyperparameterControls();

    initUploadMode();

    updateStats();
});

// ============================================
// UPLOAD MODE
// ============================================
function initUploadMode() {

    document.querySelectorAll('input[name="uploadMode"]').forEach(radio => {

        radio.addEventListener('change', (e) => {

            appState.uploadMode = e.target.value;
        });
    });
}

// ============================================
// FILE UPLOADS
// ============================================
function initFileUploads() {

    setupDropZone('refDropZone', 'ref');
    setupDropZone('prodDropZone', 'prod');
}

function setupDropZone(dropZoneId, type) {

    const dropZone = document.getElementById(dropZoneId);

    dropZone.addEventListener('click', () => {

        if (appState.uploadMode === 'folder') {

            if (type === 'ref') {
                document.getElementById('refFolderInput').click();
            } else {
                document.getElementById('prodFolderInput').click();
            }

        } else {

            if (type === 'ref') {
                document.getElementById('refInput').click();
            } else {
                document.getElementById('prodInput').click();
            }
        }
    });

    // drag over
    dropZone.addEventListener('dragover', (e) => {

        e.preventDefault();

        dropZone.classList.add('dragover');
    });

    // drag leave
    dropZone.addEventListener('dragleave', () => {

        dropZone.classList.remove('dragover');
    });

    // drop
    dropZone.addEventListener('drop', (e) => {

        e.preventDefault();

        dropZone.classList.remove('dragover');

        handleFiles(e.dataTransfer.files, type);
    });

    // normal files
    const normalInput =
        type === 'ref'
            ? document.getElementById('refInput')
            : document.getElementById('prodInput');

    normalInput.addEventListener('change', (e) => {
        handleFiles(e.target.files, type);
    });

    // folder input
    const folderInput =
        type === 'ref'
            ? document.getElementById('refFolderInput')
            : document.getElementById('prodFolderInput');

    folderInput.addEventListener('change', (e) => {
        handleFiles(e.target.files, type);
    });
}

// ============================================
// HANDLE FILES
// ============================================
function handleFiles(files, type) {

    const imageFiles = Array.from(files).filter(file =>
        file.type.startsWith('image/')
    );

    if (type === 'ref') {

        appState.refFiles = imageFiles;

        displayFileList('refFileList', imageFiles);

        document.getElementById('refUploadBtn').style.display = 'block';

    } else {

        appState.prodFiles = imageFiles;

        displayFileList('prodFileList', imageFiles);

        document.getElementById('prodUploadBtn').style.display = 'block';
    }
}

// ============================================
// DISPLAY FILES
// ============================================
function displayFileList(containerId, files) {

    const container = document.getElementById(containerId);

    container.innerHTML = '';

    files.forEach(file => {

        const div = document.createElement('div');

        div.className = 'file-item';

        div.innerHTML = `
            <i class="fas fa-image"></i>
            <span>${file.name}</span>
            <small>${formatSize(file.size)}</small>
        `;

        container.appendChild(div);
    });
}

// ============================================
// FORMAT SIZE
// ============================================
function formatSize(bytes) {

    if (bytes < 1024) return bytes + ' B';

    if (bytes < 1024 * 1024) {
        return (bytes / 1024).toFixed(1) + ' KB';
    }

    return (bytes / (1024 * 1024)).toFixed(2) + ' MB';
}

// ============================================
// UPLOAD DATASETS
// ============================================
async function uploadRefFiles() {
    await uploadDataset(appState.refFiles, 'reference');
}

async function uploadProdFiles() {
    await uploadDataset(appState.prodFiles, 'production');
}

async function uploadDataset(files, datasetType) {

    if (!files.length) {
        showError('No files selected');
        return;
    }

    try {

        setStatusBadge('uploading');

        const formData = new FormData();

        files.forEach(file => {
            formData.append('files', file);
        });

        const endpoint =
            datasetType === 'reference'
                ? '/api/upload-reference'
                : '/api/upload-production';

        const response = await fetch(endpoint, {
            method: 'POST',
            body: formData
        });

        const data = await response.json();

        if (data.status === 'success') {

            showSuccess(data.message);

            updateStats();

        } else {

            showError(data.message);
        }

        setStatusBadge('ready');

    } catch (err) {

        console.error(err);

        showError(err.message);

        setStatusBadge('error');
    }
}

// ============================================
// RUN ANALYSIS
// ============================================
async function runAnalysis() {

    try {

        document.getElementById('loadingSpinner').style.display = 'block';

        document.getElementById('analysisResult').style.display = 'none';

        setStatusBadge('analyzing');

        const hyperparams = getHyperparameters();

        const response = await fetch('/api/run-drift', {

            method: 'POST',

            headers: {
                'Content-Type': 'application/json'
            },

            body: JSON.stringify(hyperparams)
        });

        const data = await response.json();

        if (data.status === 'error') {

            showError(data.message);

            return;
        }

        appState.analysisResults = data;

        displayAnalysisResults(data);

        loadStatisticsCharts();

        setStatusBadge('ready');

    } catch (err) {

        console.error(err);

        showError(err.message);

        setStatusBadge('error');

    } finally {

        document.getElementById('loadingSpinner').style.display = 'none';

        document.getElementById('analysisResult').style.display = 'block';
    }
}

// ============================================
// DISPLAY RESULTS
// ============================================
function displayAnalysisResults(data) {

    document.getElementById('driftScore').textContent =
        data.drift_score.toFixed(4);

    document.getElementById('outlierCount').textContent =
        data.statistics.drifted_count;

    document.getElementById('resultDrift').textContent =
        data.drift_score.toFixed(4);

    document.getElementById('resultStatus').textContent =
        data.drift_detected
            ? '🚨 DRIFT DETECTED'
            : '✅ NO DRIFT';

    document.getElementById('resultRefOut').textContent =
        data.reference.outliers || 0;

    document.getElementById('resultProdOut').textContent =
        data.production.outliers || 0;

    updateInsights(data);
}

// ============================================
// STATISTICS CHARTS
// ============================================
function loadStatisticsCharts() {

    const data = appState.analysisResults;

    if (!data) return;

    document.getElementById('statsContainer').style.display = 'block';

    // ========================================
    // COMPARISON CHART
    // ========================================
    Plotly.newPlot('comparisonChart', [

        {
            x: ['Reference', 'Production'],
            y: [
                data.reference.count,
                data.production.count
            ],
            type: 'bar',
            marker: { color: '#3b82f6' }
        }

    ], { title: 'Image Count Comparison' });

    // ========================================
    // OUTLIERS CHART
    // ========================================
    Plotly.newPlot('driftChart', [

        {
            values: [
                data.reference.count - data.reference.outliers,
                data.reference.outliers,
                data.production.count - data.production.outliers,
                data.production.outliers
            ],
            labels: ['Ref Normal', 'Ref Outliers', 'Prod Normal', 'Prod Outliers'],
            type: 'pie'
        }

    ], { title: 'Outlier Distribution' });

    // ========================================
    // DRIFTED IMAGES CHART
    // ========================================
    Plotly.newPlot('distributionChart', [

        {
            x: ['Total', 'Drifted'],
            y: [
                data.production.count,
                data.statistics.drifted_count
            ],
            type: 'bar',
            marker: { color: ['#8b5cf6', '#ef4444'] }
        }

    ], { title: 'Drift Analysis' });
}

// ============================================
// 3D VISUALIZATION
// ============================================
function loadVisualization() {

    const data = appState.analysisResults;

    if (!data) return;

    // Get 3D coordinates and labels
    const ref3d = data.visualization.ref_3d;
    const prod3d = data.visualization.prod_3d;
    const refLabels = data.visualization.ref_labels;
    const prodLabels = data.visualization.prod_labels;

    // Separate normal and outlier points for reference
    const refNormalX = [], refNormalY = [], refNormalZ = [];
    const refOutlierX = [], refOutlierY = [], refOutlierZ = [];

    ref3d.forEach((point, idx) => {
        if (refLabels[idx] === -1) {
            refOutlierX.push(point[0]);
            refOutlierY.push(point[1]);
            refOutlierZ.push(point[2]);
        } else {
            refNormalX.push(point[0]);
            refNormalY.push(point[1]);
            refNormalZ.push(point[2]);
        }
    });

    // Separate normal and outlier points for production
    const prodNormalX = [], prodNormalY = [], prodNormalZ = [];
    const prodOutlierX = [], prodOutlierY = [], prodOutlierZ = [];

    prod3d.forEach((point, idx) => {
        if (prodLabels[idx] === -1) {
            prodOutlierX.push(point[0]);
            prodOutlierY.push(point[1]);
            prodOutlierZ.push(point[2]);
        } else {
            prodNormalX.push(point[0]);
            prodNormalY.push(point[1]);
            prodNormalZ.push(point[2]);
        }
    });

    // Create traces for each category
    const traces = [
        {
            x: refNormalX, y: refNormalY, z: refNormalZ,
            mode: 'markers',
            type: 'scatter3d',
            name: 'Reference (Normal)',
            marker: { size: 4, color: '#3b82f6', opacity: 0.7 }
        },
        {
            x: refOutlierX, y: refOutlierY, z: refOutlierZ,
            mode: 'markers',
            type: 'scatter3d',
            name: 'Reference (Outliers)',
            marker: { size: 6, color: '#ef4444', symbol: 'diamond', opacity: 0.9 }
        },
        {
            x: prodNormalX, y: prodNormalY, z: prodNormalZ,
            mode: 'markers',
            type: 'scatter3d',
            name: 'Production (Normal)',
            marker: { size: 4, color: '#8b5cf6', opacity: 0.7 }
        },
        {
            x: prodOutlierX, y: prodOutlierY, z: prodOutlierZ,
            mode: 'markers',
            type: 'scatter3d',
            name: 'Production (Outliers)',
            marker: { size: 6, color: '#ef4444', symbol: 'diamond', opacity: 0.9 }
        }
    ];

    const layout = {
        title: `${data.visualization.projection_type} - 3D Visualization (Red = Outliers)`,
        scene: {
            bgcolor: 'rgba(11, 18, 32, 0.8)',
            xaxis: { gridcolor: '#1e293b', color: '#94a3b8' },
            yaxis: { gridcolor: '#1e293b', color: '#94a3b8' },
            zaxis: { gridcolor: '#1e293b', color: '#94a3b8' }
        },
        paper_bgcolor: 'rgba(15, 23, 42, 1)',
        plot_bgcolor: 'rgba(15, 23, 42, 1)',
        font: { color: '#cbd5e1' },
        margin: { l: 0, r: 0, t: 40, b: 0 },
        showlegend: true,
        legend: { x: 0.02, y: 0.98, bgcolor: 'rgba(15, 23, 42, 0.9)', bordercolor: '#1e293b', borderwidth: 1 }
    };

    Plotly.newPlot('plotContainer', traces, layout, { responsive: true });
}

// ============================================
// HYPERPARAMETERS
// ============================================
function initHyperparameterControls() {

    const sliders = document.querySelectorAll('.slider');

    sliders.forEach(slider => {

        slider.addEventListener('input', () => {

            const valueSpan =
                document.getElementById(slider.id + 'Value');

            valueSpan.textContent = slider.value;
        });
    });
}

function getHyperparameters() {

    return {

        drift_threshold:
            parseFloat(document.getElementById('driftThreshold').value),

        lof_neighbors:
            parseInt(document.getElementById('lofNeighbors').value),

        lof_contamination:
            parseFloat(document.getElementById('lofContamination').value),

        pca_components:
            parseInt(document.getElementById('pcaComponents').value),

        binomial_n:
            parseInt(document.getElementById('binomialN').value),

        binomial_p:
            parseFloat(document.getElementById('binomialP').value)
    };
}

function saveHyperparams() {

    const params = getHyperparameters();

    console.log("Saved Hyperparameters:", params);

    document.getElementById('hyperparamStatus').innerHTML = `
        <p style="color:#22c55e;">
            ✅ Hyperparameters Saved
        </p>
    `;
}

// ============================================
// INSIGHTS
// ============================================
function updateInsights(data) {

    const total =
        data.production.count;

    const drifted =
        data.statistics.drifted_count;

    const quality =
        ((total - drifted) / total) * 100;

    document.getElementById('qualityFill').style.width =
        quality + '%';

    document.getElementById('qualityText').textContent =
        `${quality.toFixed(1)}% clean production images`;
}

// ============================================
// UPDATE STATS
// ============================================
async function updateStats() {

    try {

        const response = await fetch('/api/stats');

        const data = await response.json();

        document.getElementById('refCount').textContent =
            data.reference.count;

        document.getElementById('prodCount').textContent =
            data.production.count;

    } catch (err) {

        console.error(err);
    }
}

// ============================================
// STATUS BADGE
// ============================================
function setStatusBadge(status) {

    const badge = document.getElementById('statusBadge');

    let color = '#22c55e';
    let text = 'Ready';

    if (status === 'uploading') {
        color = '#f59e0b';
        text = 'Uploading';
    }

    if (status === 'analyzing') {
        color = '#3b82f6';
        text = 'Analyzing';
    }

    if (status === 'error') {
        color = '#ef4444';
        text = 'Error';
    }

    badge.innerHTML = `
        <span class="dot" style="background:${color}"></span>
        <span>${text}</span>
    `;
}

// ============================================
// MODALS
// ============================================
function showError(message) {

    document.getElementById('errorMessage').textContent = message;

    document.getElementById('errorModal').classList.add('active');
}

function showSuccess(message) {

    document.getElementById('successMessage').textContent = message;

    document.getElementById('successModal').classList.add('active');
}

function closeModal(id) {

    document.getElementById(id).classList.remove('active');
}

// ============================================
// CLEAR ALL DATA
// ============================================
async function clearAllData() {

    try {

        const response = await fetch('/api/clear', {
            method: 'POST'
        });

        const data = await response.json();

        if (data.status === 'success') {

            showSuccess('All data cleared');

            location.reload();
        }

    } catch (err) {

        showError(err.message);
    }
}