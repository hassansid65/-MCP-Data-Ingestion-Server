// Global state
let currentChunks = [];
let currentEmbeddings = [];

// Initialize on page load
document.addEventListener('DOMContentLoaded', function() {
    loadStats();
    loadDocuments();
});

// Load statistics
async function loadStats() {
    try {
        const response = await fetch('/api/stats');
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('total-docs').textContent = data.total_documents;
            document.getElementById('pdf-count').textContent = data.by_type.pdf || 0;
            document.getElementById('excel-count').textContent = (data.by_type.excel || 0) + (data.by_type.csv || 0);
            document.getElementById('other-count').textContent = 
                (data.by_type.json || 0) + (data.by_type.web || 0) + (data.by_type.txt || 0) + (data.by_type.doc || 0);
        }
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Upload file
async function uploadFile() {
    const fileInput = document.getElementById('file-input');
    const statusDiv = document.getElementById('upload-status');
    
    if (!fileInput.files.length) {
        showStatus('Please select a file', 'error');
        return;
    }
    
    const formData = new FormData();
    formData.append('file', fileInput.files[0]);
    
    showStatus('Processing file...', 'success');
    
    try {
        const response = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStatus(data.message, 'success');
            currentChunks = data.chunks;
            currentEmbeddings = data.embeddings;
            displayProcessedData();
            displayEmbeddings();
            loadStats();
            loadDocuments();
        } else {
            showStatus('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showStatus('Error uploading file: ' + error.message, 'error');
    }
}

// Ingest URL
async function ingestUrl() {
    const urlInput = document.getElementById('url-input');
    const url = urlInput.value.trim();
    
    if (!url) {
        showStatus('Please enter a URL', 'error');
        return;
    }
    
    showStatus('Processing URL...', 'success');
    
    try {
        const response = await fetch('/api/ingest_url', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ url })
        });
        
        const data = await response.json();
        
        if (data.success) {
            showStatus(data.message, 'success');
            currentChunks = data.chunks;
            currentEmbeddings = data.embeddings;
            displayProcessedData();
            displayEmbeddings();
            loadStats();
            loadDocuments();
        } else {
            showStatus('Error: ' + data.error, 'error');
        }
    } catch (error) {
        showStatus('Error ingesting URL: ' + error.message, 'error');
    }
}

// Search
async function search() {
    const query = document.getElementById('search-query').value.trim();
    const sourceType = document.getElementById('source-type-filter').value;
    const topK = parseInt(document.getElementById('top-k').value);
    
    if (!query) {
        alert('Please enter a search query');
        return;
    }
    
    const resultsDiv = document.getElementById('search-results');
    resultsDiv.innerHTML = '<div class="loading">Searching...</div>';
    
    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                query,
                top_k: topK,
                source_type: sourceType || null
            })
        });
        
        const data = await response.json();
        
        if (data.success) {
            displaySearchResults(data.results);
        } else {
            resultsDiv.innerHTML = `<div class="error">Error: ${data.error}</div>`;
        }
    } catch (error) {
        resultsDiv.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
}

// Load documents
async function loadDocuments() {
    const docsDiv = document.getElementById('documents-list');
    docsDiv.innerHTML = '<div class="loading">Loading documents...</div>';
    
    try {
        const response = await fetch('/api/documents?limit=50');
        const data = await response.json();
        
        if (data.success) {
            displayDocuments(data.documents);
        } else {
            docsDiv.innerHTML = `<div class="error">Error: ${data.error}</div>`;
        }
    } catch (error) {
        docsDiv.innerHTML = `<div class="error">Error: ${error.message}</div>`;
    }
}

// Display processed data
function displayProcessedData() {
    const container = document.getElementById('processed-data');
    
    if (!currentChunks.length) {
        container.innerHTML = '<div class="empty-state">No processed data yet</div>';
        return;
    }
    
    let html = '';
    
    currentChunks.forEach((chunk, index) => {
        const metadata = chunk.metadata;
        html += `
            <div class="chunk-item">
                <div class="chunk-header">
                    <span>Chunk ${index + 1}</span>
                    <span>${metadata.source_type.toUpperCase()}</span>
                </div>
                <div class="metadata">
                    <span>📄 ${metadata.source}</span>
                    ${metadata.page ? `<span>Page ${metadata.page}</span>` : ''}
                    ${metadata.has_table ? '<span>📊 Contains Table</span>' : ''}
                </div>
                <div class="chunk-content">${escapeHtml(chunk.content)}</div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// Display embeddings
function displayEmbeddings() {
    const container = document.getElementById('embeddings-display');
    
    if (!currentEmbeddings.length) {
        container.innerHTML = '<div class="empty-state">No embeddings yet</div>';
        return;
    }
    
    let html = `<p><strong>Generated ${currentEmbeddings.length} embeddings using BGE-M3 (1024 dimensions)</strong></p>`;
    
    currentEmbeddings.forEach((embedding, index) => {
        const preview = embedding.slice(0, 10).map(v => v.toFixed(4)).join(', ');
        html += `
            <div class="chunk-item">
                <div class="chunk-header">
                    <span>Embedding ${index + 1}</span>
                    <span>Dimension: 1024</span>
                </div>
                <div class="embedding-preview">
                    [${preview}, ... (${embedding.length} values)]
                </div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// Display search results
function displaySearchResults(results) {
    const container = document.getElementById('search-results');
    
    if (!results.length) {
        container.innerHTML = '<div class="empty-state">No results found</div>';
        return;
    }
    
    let html = '';
    
    results.forEach((result, index) => {
        const similarity = (result.distance * 100).toFixed(2);
        html += `
            <div class="search-result">
                <div class="result-header">
                    <span>Result ${index + 1}</span>
                    <span>Similarity: ${similarity}%</span>
                </div>
                <div class="metadata">
                    <span>📄 ${result.source}</span>
                    <span>${result.source_type.toUpperCase()}</span>
                </div>
                <div class="result-content">${escapeHtml(result.content)}</div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// Display documents
function displayDocuments(documents) {
    const container = document.getElementById('documents-list');
    
    if (!documents.length) {
        container.innerHTML = '<div class="empty-state">No documents stored yet</div>';
        return;
    }
    
    let html = `<p><strong>Showing ${documents.length} documents</strong></p>`;
    
    documents.forEach((doc) => {
        const preview = doc.content.substring(0, 300);
        html += `
            <div class="document-item">
                <div class="document-header">
                    <span>ID: ${doc.id}</span>
                    <span>${doc.source_type.toUpperCase()}</span>
                </div>
                <div class="metadata">
                    <span>📄 ${doc.source}</span>
                </div>
                <div class="document-content">${escapeHtml(preview)}...</div>
            </div>
        `;
    });
    
    container.innerHTML = html;
}

// Show status message
function showStatus(message, type) {
    const statusDiv = document.getElementById('upload-status');
    statusDiv.textContent = message;
    statusDiv.className = `status-message ${type}`;
    
    if (type === 'success') {
        setTimeout(() => {
            statusDiv.style.display = 'none';
        }, 5000);
    }
}

// Escape HTML
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
