// Legal Memo Generator - Frontend JavaScript

let currentMemo = null;

async function generateMemo() {
    const queryInput = document.getElementById('queryInput');
    const query = queryInput.value.trim();

    if (!query) {
        showError('Please enter a legal query.');
        return;
    }

    // Disable button and show loading
    const generateBtn = document.getElementById('generateBtn');
    generateBtn.disabled = true;
    generateBtn.textContent = 'Generating...';

    // Hide previous results and errors
    document.getElementById('memoContainer').style.display = 'none';
    document.getElementById('errorContainer').style.display = 'none';
    document.getElementById('loadingContainer').style.display = 'block';

    try {
        const response = await fetch('/api/generate-memo', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({ query: query })
        });

        const data = await response.json();

        if (data.success) {
            currentMemo = data.memo;
            displayMemo(data.memo);
            displayCitations(data.annotations, data.memo.citations);
            document.getElementById('memoContainer').style.display = 'block';
        } else {
            showError(data.error || 'An error occurred while generating the memo.');
        }
    } catch (error) {
        console.error('Error:', error);
        showError('Failed to connect to the server. Please check your connection and try again.');
    } finally {
        // Re-enable button
        generateBtn.disabled = false;
        generateBtn.textContent = 'Generate Legal Memo';
        document.getElementById('loadingContainer').style.display = 'none';
    }
}

function displayMemo(memo) {
    const memoContent = document.getElementById('memoContent');

    // Build the memo HTML
    let html = `
        <div class="memo-section">
            <div class="memo-title">${escapeHtml(memo.title)}</div>
            <div class="memo-date">Date: ${escapeHtml(memo.date)}</div>
        </div>
    `;

    // Issues Section
    if (memo.issues && memo.issues.length > 0) {
        html += `
            <div class="memo-section">
                <h3>Issues Presented</h3>
        `;
        memo.issues.forEach(issue => {
            html += `
                <div class="issue-item">
                    <div class="issue-number">Issue ${issue.issue_number}</div>
                    <div>${escapeHtml(issue.description)}</div>
                </div>
            `;
        });
        html += `</div>`;
    }

    // Analysis Section
    if (memo.analysis && memo.analysis.length > 0) {
        html += `
            <div class="memo-section">
                <h3>Analysis and Discussion</h3>
        `;
        memo.analysis.forEach(item => {
            html += `
                <div class="analysis-item">
                    <div class="analysis-number">Analysis for Issue ${item.issue_number}</div>

                    <div class="subsection">
                        <div class="subsection-title">Legal Framework:</div>
                        <div>${escapeHtml(item.legal_framework)}</div>
                    </div>

                    <div class="subsection">
                        <div class="subsection-title">Application:</div>
                        <div>${escapeHtml(item.application)}</div>
                    </div>

                    <div class="subsection">
                        <div class="subsection-title">Discussion:</div>
                        <div>${escapeHtml(item.discussion)}</div>
                    </div>
                </div>
            `;
        });
        html += `</div>`;
    }

    // Conclusion Section
    html += `
        <div class="memo-section">
            <h3>Conclusion</h3>
            <div class="conclusion-text">${escapeHtml(memo.conclusion)}</div>
        </div>
    `;

    // Recommendations Section
    if (memo.recommendations && memo.recommendations.length > 0) {
        html += `
            <div class="memo-section">
                <h3>Recommendations</h3>
        `;
        memo.recommendations.forEach(rec => {
            const priorityClass = `priority-${rec.priority}`;
            html += `
                <div class="recommendation-item">
                    <div class="recommendation-number">
                        Recommendation ${rec.recommendation_number}
                        <span class="recommendation-priority ${priorityClass}">
                            ${rec.priority.toUpperCase()} PRIORITY
                        </span>
                    </div>
                    <div>${escapeHtml(rec.description)}</div>
                </div>
            `;
        });
        html += `</div>`;
    }

    memoContent.innerHTML = html;
}

function displayCitations(annotations, memoCitations) {
    const citationsList = document.getElementById('citationsList');

    if (!annotations || annotations.length === 0) {
        citationsList.innerHTML = '<p>No web sources were consulted for this memo.</p>';
        return;
    }

    let html = '';

    // Display URL annotations from web search
    annotations.forEach((ann, index) => {
        if (ann.url) {
            html += `
                <div class="citation-item">
                    <strong>[${index + 1}]</strong>
                    ${ann.title ? `<strong>${escapeHtml(ann.title)}</strong><br>` : ''}
                    <a href="${escapeHtml(ann.url)}" target="_blank" class="citation-link">
                        ${escapeHtml(ann.url)}
                    </a>
                </div>
            `;
        }
    });

    // Also display citations from the memo structure
    if (memoCitations && memoCitations.length > 0) {
        memoCitations.forEach(citation => {
            html += `
                <div class="citation-item">
                    <strong>[${citation.citation_number}]</strong>
                    ${escapeHtml(citation.source)}
                </div>
            `;
        });
    }

    citationsList.innerHTML = html || '<p>No citations available.</p>';
}

function showError(message) {
    const errorContainer = document.getElementById('errorContainer');
    const errorMessage = document.getElementById('errorMessage');

    errorMessage.textContent = message;
    errorContainer.style.display = 'block';

    // Scroll to error
    errorContainer.scrollIntoView({ behavior: 'smooth', block: 'center' });
}

function dismissError() {
    document.getElementById('errorContainer').style.display = 'none';
}

function exportMemo() {
    if (!currentMemo) {
        alert('No memo to export');
        return;
    }

    // Create a formatted text version
    let text = `LEGAL MEMORANDUM\n\n`;
    text += `Title: ${currentMemo.title}\n`;
    text += `Date: ${currentMemo.date}\n\n`;

    text += `ISSUES PRESENTED\n`;
    text += `${'='.repeat(50)}\n\n`;
    currentMemo.issues.forEach(issue => {
        text += `Issue ${issue.issue_number}:\n${issue.description}\n\n`;
    });

    text += `ANALYSIS AND DISCUSSION\n`;
    text += `${'='.repeat(50)}\n\n`;
    currentMemo.analysis.forEach(item => {
        text += `Analysis for Issue ${item.issue_number}\n\n`;
        text += `Legal Framework:\n${item.legal_framework}\n\n`;
        text += `Application:\n${item.application}\n\n`;
        text += `Discussion:\n${item.discussion}\n\n`;
        text += `${'-'.repeat(50)}\n\n`;
    });

    text += `CONCLUSION\n`;
    text += `${'='.repeat(50)}\n\n`;
    text += `${currentMemo.conclusion}\n\n`;

    text += `RECOMMENDATIONS\n`;
    text += `${'='.repeat(50)}\n\n`;
    currentMemo.recommendations.forEach(rec => {
        text += `${rec.recommendation_number}. [${rec.priority.toUpperCase()} PRIORITY] ${rec.description}\n\n`;
    });

    if (currentMemo.citations && currentMemo.citations.length > 0) {
        text += `CITATIONS\n`;
        text += `${'='.repeat(50)}\n\n`;
        currentMemo.citations.forEach(citation => {
            text += `[${citation.citation_number}] ${citation.source}\n\n`;
        });
    }

    // Create and download file
    const blob = new Blob([text], { type: 'text/plain' });
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `legal-memo-${currentMemo.date}.txt`;
    document.body.appendChild(a);
    a.click();
    window.URL.revokeObjectURL(url);
    document.body.removeChild(a);
}

function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// Allow Enter key to submit (with Ctrl/Cmd)
document.getElementById('queryInput').addEventListener('keydown', function(e) {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
        generateMemo();
    }
});
