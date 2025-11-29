// Government Service Navigator - Modern UI/UX JavaScript

// Global state
let currentTab = null;
let progressInterval = null;

// Service card navigation
function showTab(tabName) {
    // Update progress bar
    updateProgressBar(20);
    
    // Hide services grid and show back button
    document.querySelector('.services-grid').style.display = 'none';
    document.getElementById('backToServices').style.display = 'block';
    
    // Hide all tab contents
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(tab => tab.classList.remove('active'));
    
    // Remove active class from all service cards
    const serviceCards = document.querySelectorAll('.service-card');
    serviceCards.forEach(card => card.classList.remove('active'));
    
    // Show selected tab and mark card as active
    document.getElementById(tabName).classList.add('active');
    const activeCard = document.querySelector(`[data-tab="${tabName}"]`);
    if (activeCard) {
        activeCard.classList.add('active');
    }
    
    currentTab = tabName;
    updateStatusIndicator(`${tabName.charAt(0).toUpperCase() + tabName.slice(1)} Active`);
}

// Show services grid
function showServices() {
    document.querySelector('.services-grid').style.display = 'grid';
    document.getElementById('backToServices').style.display = 'none';
    
    // Hide all tab contents
    const tabContents = document.querySelectorAll('.tab-content');
    tabContents.forEach(tab => tab.classList.remove('active'));
    
    // Remove active class from all service cards
    const serviceCards = document.querySelectorAll('.service-card');
    serviceCards.forEach(card => card.classList.remove('active'));
    
    currentTab = null;
    updateProgressBar(0);
    updateStatusIndicator('Ready');
}

// Progress bar management
function updateProgressBar(percentage) {
    const progressBar = document.getElementById('progressBar');
    progressBar.style.width = percentage + '%';
}

// Status indicator management
function updateStatusIndicator(status) {
    const indicator = document.getElementById('statusIndicator');
    indicator.innerHTML = `<i class="fas fa-circle"></i> ${status}`;
}

// Clear form function
function clearForm(formId) {
    const form = document.getElementById(formId);
    form.reset();
    showToast('Form cleared', 'success');
}

// Enhanced loading management
function showLoading(title = 'Processing Request', message = 'Our AI agents are analyzing your information...') {
    const loadingOverlay = document.getElementById('loading');
    const loadingTitle = document.getElementById('loadingTitle');
    const loadingMessage = document.getElementById('loadingMessage');
    const loadingProgress = document.getElementById('loadingProgress');
    
    loadingTitle.textContent = title;
    loadingMessage.textContent = message;
    loadingOverlay.style.display = 'flex';
    
    // Simulate progress
    let progress = 0;
    progressInterval = setInterval(() => {
        progress += Math.random() * 15;
        if (progress > 90) progress = 90;
        loadingProgress.style.width = progress + '%';
    }, 200);
    
    updateStatusIndicator('Processing...');
}

function hideLoading() {
    const loadingOverlay = document.getElementById('loading');
    const loadingProgress = document.getElementById('loadingProgress');
    
    // Complete progress
    loadingProgress.style.width = '100%';
    
    setTimeout(() => {
        loadingOverlay.style.display = 'none';
        loadingProgress.style.width = '0%';
        if (progressInterval) {
            clearInterval(progressInterval);
            progressInterval = null;
        }
        updateStatusIndicator(currentTab ? `${currentTab.charAt(0).toUpperCase() + currentTab.slice(1)} Active` : 'Ready');
    }, 500);
}

// Toast notification system
function showToast(message, type = 'success', duration = 5000) {
    const toastContainer = document.getElementById('toastContainer');
    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    
    const icon = type === 'success' ? 'check-circle' : type === 'error' ? 'exclamation-triangle' : 'info-circle';
    
    toast.innerHTML = `
        <div style="display: flex; align-items: center; gap: 12px;">
            <i class="fas fa-${icon}" style="color: var(--${type}-color);"></i>
            <span>${message}</span>
            <button onclick="this.parentElement.parentElement.remove()" style="background: none; border: none; cursor: pointer; margin-left: auto;">
                <i class="fas fa-times"></i>
            </button>
        </div>
    `;
    
    toastContainer.appendChild(toast);
    
    // Auto remove after duration
    setTimeout(() => {
        if (toast.parentElement) {
            toast.remove();
        }
    }, duration);
}

// Enhanced error/success display
function showError(message, containerId) {
    const container = document.getElementById(containerId);
    container.innerHTML = `<div class="error-message">${message}</div>`;
    container.style.display = 'block';
    showToast(message, 'error');
}

function showSuccess(message, containerId) {
    const container = document.getElementById(containerId);
    container.innerHTML = `<div class="success-message">${message}</div>`;
    container.style.display = 'block';
    showToast(message, 'success');
}

// Eligibility form handler
document.getElementById('eligibilityForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    updateProgressBar(40);
    showLoading('Analyzing Eligibility', 'Our AI agents are evaluating your profile against service requirements...');
    
    const formData = {
        user_profile: {
            age: parseInt(document.getElementById('age').value) || null,
            income: parseFloat(document.getElementById('income').value) || null,
            employment_status: document.getElementById('employmentStatus').value || null,
            location: document.getElementById('location').value || null,
            family_size: parseInt(document.getElementById('familySize').value) || null,
            veteran_status: document.getElementById('veteranStatus').checked,
            disability_status: document.getElementById('disabilityStatus').checked
        },
        service_type: document.getElementById('serviceType').value,
        location: document.getElementById('location').value
    };
    
    try {
        const response = await fetch('/api/check-eligibility', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            updateProgressBar(80);
            displayEligibilityResults(result);
            showToast('Eligibility analysis completed successfully!', 'success');
        } else {
            showError(result.error || 'Failed to check eligibility', 'eligibilityContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'eligibilityContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
});

function displayEligibilityResults(result) {
    const container = document.getElementById('eligibilityContent');
    const eligibility = result.eligibility;
    
    let html = `
        <div class="card">
            <h4><i class="fas fa-clipboard-check"></i> Eligibility Status</h4>
            <p class="${eligibility.eligible ? 'status-eligible' : 'status-not-eligible'}">
                ${eligibility.eligible ? 'Eligible' : 'Not Eligible'}
            </p>
            <p><strong>Analysis:</strong> ${eligibility.reason}</p>
            <div class="confidence-score">
                <i class="fas fa-chart-line"></i> 
                AI Confidence: ${(eligibility.confidence * 100).toFixed(0)}%
            </div>
        </div>
    `;
    
    if (eligibility.required_actions.length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-tasks"></i> Next Steps</h4>
                <ul class="action-list">
                    ${eligibility.required_actions.map(action => `<li>${action}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    if (result.documents && result.documents.required_documents.length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-file-alt"></i> Required Documents</h4>
                <ul class="document-list">
                    ${result.documents.required_documents.map(doc => 
                        `<li>
                            <div>
                                <strong>${doc.name}</strong> 
                                <span class="${doc.required ? 'status-eligible' : 'status-not-eligible'}" style="font-size: 0.8em;">
                                    ${doc.required ? 'Required' : 'Optional'}
                                </span>
                                <br><small>${doc.description}</small>
                            </div>
                        </li>`
                    ).join('')}
                </ul>
            </div>
        `;
    }
    
    if (result.local_offices && result.local_offices.offices.length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-map-marker-alt"></i> Nearby Offices (${result.local_offices.total_found} found)</h4>
                ${result.local_offices.offices.slice(0, 3).map(office => `
                    <div class="office-card">
                        <h4>${office.name}</h4>
                        <p><i class="fas fa-map-pin"></i> <strong>Address:</strong> ${office.address}</p>
                        <p><i class="fas fa-phone"></i> <strong>Phone:</strong> ${office.phone}</p>
                        <p><i class="fas fa-clock"></i> <strong>Hours:</strong> ${office.hours}</p>
                        <div class="office-services">
                            ${office.services.map(service => `<span class="service-tag">${service}</span>`).join('')}
                        </div>
                    </div>
                `).join('')}
            </div>
        `;
    }
    
    container.innerHTML = html;
    document.getElementById('eligibilityResults').style.display = 'block';
}

// Document checklist form handler
document.getElementById('documentForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    updateProgressBar(40);
    showLoading('Generating Checklist', 'Creating personalized document requirements...');
    
    const formData = {
        service_type: document.getElementById('docServiceType').value,
        region: document.getElementById('region').value
    };
    
    try {
        const response = await fetch('/api/document-checklist', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            updateProgressBar(80);
            displayDocumentResults(result);
            showToast('Document checklist generated successfully!', 'success');
        } else {
            showError(result.error || 'Failed to get document checklist', 'documentContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'documentContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
});

function displayDocumentResults(result) {
    const container = document.getElementById('documentContent');
    
    let html = `
        <div class="card">
            <h4><i class="fas fa-clipboard-list"></i> Document Checklist</h4>
            <ul class="document-list">
                ${result.documents.map(doc => `
                    <li>
                        <div>
                            <strong>${doc.name}</strong> 
                            <span class="${doc.required ? 'status-eligible' : 'status-not-eligible'}" style="font-size: 0.8em;">
                                ${doc.required ? 'Required' : 'Optional'}
                            </span>
                            <br><small>${doc.description}</small>
                            ${doc.alternatives.length > 0 ? 
                                `<br><small><i class="fas fa-exchange-alt"></i> <strong>Alternatives:</strong> ${doc.alternatives.join(', ')}</small>` : ''}
                        </div>
                    </li>
                `).join('')}
            </ul>
        </div>
    `;
    
    if (Object.keys(result.region_specific).length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-map"></i> Region-Specific Requirements</h4>
                ${Object.entries(result.region_specific).map(([region, requirements]) => `
                    <p><strong><i class="fas fa-location-dot"></i> ${region}:</strong></p>
                    <ul class="document-list">
                        ${requirements.map(req => `<li>${req}</li>`).join('')}
                    </ul>
                `).join('')}
            </div>
        `;
    }
    
    container.innerHTML = html;
    document.getElementById('documentResults').style.display = 'block';
}

// Office finder form handler
document.getElementById('officeForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    updateProgressBar(40);
    showLoading('Finding Offices', 'Searching for government offices near you...');
    
    const formData = {
        location: document.getElementById('officeLocation').value,
        service_type: document.getElementById('officeServiceType').value
    };
    
    try {
        const response = await fetch('/api/find-offices', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok) {
            updateProgressBar(80);
            displayOfficeResults(result);
            showToast(`Found ${result.total_found} office(s) near you!`, 'success');
        } else {
            showError(result.error || 'Failed to find offices', 'officeContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'officeContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
});

function displayOfficeResults(result) {
    const container = document.getElementById('officeContent');
    
    if (result.offices.length === 0) {
        container.innerHTML = `
            <div class="card">
                <h4><i class="fas fa-search"></i> No Results Found</h4>
                <p>No offices found for your search criteria. Try expanding your search area or checking nearby cities.</p>
            </div>
        `;
    } else {
        let html = `
            <div class="card">
                <h4><i class="fas fa-map-marker-alt"></i> Search Results</h4>
                <p>Found <strong>${result.total_found}</strong> office(s) matching your criteria</p>
            </div>
        `;
        
        html += result.offices.map(office => `
            <div class="office-card">
                <h4>${office.name}</h4>
                <p><i class="fas fa-map-pin"></i> <strong>Address:</strong> ${office.address}</p>
                <p><i class="fas fa-phone"></i> <strong>Phone:</strong> 
                    <a href="tel:${office.phone}" style="color: var(--primary-color);">${office.phone}</a>
                </p>
                <p><i class="fas fa-clock"></i> <strong>Hours:</strong> ${office.hours}</p>
                <div class="office-services">
                    ${office.services.map(service => `<span class="service-tag">${service}</span>`).join('')}
                </div>
            </div>
        `).join('');
        
        container.innerHTML = html;
    }
    
    document.getElementById('officeResults').style.display = 'block';
}

// Form analysis function
async function analyzeForm() {
    updateProgressBar(30);
    showLoading('Analyzing Form', 'Processing document and extracting form fields...');
    
    const formText = document.getElementById('formText').value;
    const pdfFile = document.getElementById('pdfUpload').files[0];
    const serviceType = document.getElementById('formServiceType').value;
    
    try {
        let result;
        
        if (pdfFile) {
            // Handle PDF upload
            const formData = new FormData();
            formData.append('file', pdfFile);
            if (serviceType) formData.append('document_type', serviceType);
            
            const response = await fetch('/api/extract-document', {
                method: 'POST',
                body: formData
            });
            
            result = await response.json();
            
            if (response.ok && result.success) {
                updateProgressBar(60);
                // If PDF extraction was successful, analyze the extracted text
                const analysisResponse = await fetch('/api/form-guidance', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json'
                    },
                    body: JSON.stringify({
                        form_text: result.extracted_text,
                        service_type: serviceType
                    })
                });
                
                const analysisResult = await analysisResponse.json();
                
                if (analysisResponse.ok) {
                    updateProgressBar(90);
                    displayFormResults(analysisResult, result.extracted_text);
                    showToast('Form analysis completed successfully!', 'success');
                } else {
                    showError(analysisResult.error || 'Failed to analyze form', 'formContent');
                }
            } else {
                showError(result.error || 'Failed to extract PDF content', 'formContent');
            }
        } else if (formText.trim()) {
            // Handle text input
            const response = await fetch('/api/form-guidance', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    form_text: formText,
                    service_type: serviceType
                })
            });
            
            result = await response.json();
            
            if (response.ok) {
                updateProgressBar(90);
                displayFormResults(result);
                showToast('Form analysis completed successfully!', 'success');
            } else {
                showError(result.error || 'Failed to analyze form', 'formContent');
            }
        } else {
            showError('Please provide form text or upload a PDF file', 'formContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'formContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
}

function displayFormResults(result, extractedText = null) {
    const container = document.getElementById('formContent');
    
    let html = '';
    
    if (extractedText) {
        html += `
            <div class="card">
                <h4><i class="fas fa-file-text"></i> Document Preview</h4>
                <div style="background: var(--gray-50); padding: var(--spacing-4); border-radius: var(--radius-md); border-left: 4px solid var(--primary-color);">
                    <p style="font-family: monospace; font-size: var(--font-size-sm); line-height: 1.4;">
                        ${extractedText.substring(0, 300)}${extractedText.length > 300 ? '...' : ''}
                    </p>
                </div>
                <p style="margin-top: var(--spacing-2); font-size: var(--font-size-sm); color: var(--gray-600);">
                    <i class="fas fa-info-circle"></i> Showing first 300 characters of extracted text
                </p>
            </div>
        `;
    }
    
    if (result.fields && result.fields.length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-list-ul"></i> Form Fields Identified</h4>
                <ul class="document-list">
                    ${result.fields.map(field => `
                        <li>
                            <div>
                                <strong>${field.name}</strong> 
                                <span style="background: var(--gray-200); padding: 2px 8px; border-radius: 12px; font-size: 0.75em; margin: 0 8px;">
                                    ${field.type}
                                </span>
                                <span class="${field.required ? 'status-eligible' : 'status-not-eligible'}" style="font-size: 0.8em;">
                                    ${field.required ? 'Required' : 'Optional'}
                                </span>
                                <br><small>${field.description}</small>
                            </div>
                        </li>
                    `).join('')}
                </ul>
            </div>
        `;
    }
    
    if (result.instructions && result.instructions.length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-list-ol"></i> Step-by-Step Instructions</h4>
                <ol class="instruction-list" style="counter-reset: step-counter;">
                    ${result.instructions.map((instruction, index) => `
                        <li style="counter-increment: step-counter;">
                            <div style="display: flex; align-items: flex-start; gap: var(--spacing-3);">
                                <span style="background: var(--primary-color); color: white; border-radius: 50%; width: 24px; height: 24px; display: flex; align-items: center; justify-content: center; font-size: var(--font-size-sm); font-weight: bold; flex-shrink: 0;">
                                    ${index + 1}
                                </span>
                                <span>${instruction}</span>
                            </div>
                        </li>
                    `).join('')}
                </ol>
            </div>
        `;
    }
    
    if (result.tips && result.tips.length > 0) {
        html += `
            <div class="card">
                <h4><i class="fas fa-lightbulb"></i> Pro Tips</h4>
                <ul class="action-list">
                    ${result.tips.map(tip => `<li>${tip}</li>`).join('')}
                </ul>
            </div>
        `;
    }
    
    container.innerHTML = html;
    document.getElementById('formResults').style.display = 'block';
}

// Reminder form handler
document.getElementById('reminderForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    updateProgressBar(40);
    showLoading('Setting Reminder', 'Configuring intelligent deadline notifications...');
    
    const formData = {
        service_type: document.getElementById('reminderServiceType').value,
        deadline_date: document.getElementById('deadlineDate').value,
        user_email: document.getElementById('userEmail').value,
        reminder_days: [7, 3, 1] // Default reminder schedule
    };
    
    try {
        const response = await fetch('/api/set-reminder', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            updateProgressBar(80);
            displayReminderResults(result);
            showToast('Smart reminder set successfully!', 'success');
        } else {
            showError(result.error || 'Failed to set reminder', 'reminderContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'reminderContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
});

function displayReminderResults(result) {
    const container = document.getElementById('reminderContent');
    
    const html = `
        <div class="card">
            <h4><i class="fas fa-bell-plus"></i> Reminder Configured</h4>
            <div style="background: var(--success-color); color: white; padding: var(--spacing-4); border-radius: var(--radius-md); margin-bottom: var(--spacing-4);">
                <i class="fas fa-check-circle"></i> Your smart reminder has been set up successfully!
            </div>
            <p><i class="fas fa-id-card"></i> <strong>Reminder ID:</strong> <code>${result.reminder_id}</code></p>
            <p><i class="fas fa-calendar"></i> <strong>Deadline:</strong> ${new Date(result.deadline_date).toLocaleDateString()}</p>
            <p><i class="fas fa-bell"></i> <strong>Scheduled Notifications:</strong> ${result.reminder_count}</p>
            ${result.next_reminder ? `<p><i class="fas fa-clock"></i> <strong>Next Reminder:</strong> ${new Date(result.next_reminder).toLocaleDateString()}</p>` : ''}
        </div>
    `;
    
    container.innerHTML = html;
    document.getElementById('reminderResults').style.display = 'block';
}

// Load user reminders
async function loadReminders() {
    const userEmail = document.getElementById('userEmail').value;
    
    if (!userEmail) {
        showError('Please enter your email address first', 'activeReminderContent');
        return;
    }
    
    updateProgressBar(30);
    showLoading('Loading Reminders', 'Fetching your active reminders...');
    
    try {
        const response = await fetch(`/api/reminders?user_email=${encodeURIComponent(userEmail)}`);
        const result = await response.json();
        
        if (response.ok) {
            updateProgressBar(80);
            displayActiveReminders(result.reminders);
            showToast(`Loaded ${result.reminders.length} reminder(s)`, 'success');
        } else {
            showError(result.error || 'Failed to load reminders', 'activeReminderContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'activeReminderContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
}

function displayActiveReminders(reminders) {
    const container = document.getElementById('activeReminderContent');
    
    if (reminders.length === 0) {
        container.innerHTML = `
            <div class="card">
                <h4><i class="fas fa-bell-slash"></i> No Active Reminders</h4>
                <p>You don't have any active reminders. Set up a reminder above to get notified about important deadlines.</p>
            </div>
        `;
    } else {
        let html = reminders.map(reminder => {
            const daysUntilDeadline = Math.ceil((new Date(reminder.deadline_date) - new Date()) / (1000 * 60 * 60 * 24));
            const urgencyClass = daysUntilDeadline <= 3 ? 'error' : daysUntilDeadline <= 7 ? 'warning' : 'success';
            
            return `
                <div class="card">
                    <h4><i class="fas fa-bell"></i> ${reminder.service_type.charAt(0).toUpperCase() + reminder.service_type.slice(1)} Benefits</h4>
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: var(--spacing-3);">
                        <span class="status-${urgencyClass === 'error' ? 'not-eligible' : 'eligible'}">
                            ${daysUntilDeadline > 0 ? `${daysUntilDeadline} days remaining` : 'Deadline passed'}
                        </span>
                        <span style="background: var(--gray-200); padding: 2px 8px; border-radius: 12px; font-size: 0.75em;">
                            ${reminder.status}
                        </span>
                    </div>
                    <p><i class="fas fa-calendar"></i> <strong>Deadline:</strong> ${new Date(reminder.deadline_date).toLocaleDateString()}</p>
                    <p><i class="fas fa-bell"></i> <strong>Remaining Notifications:</strong> ${reminder.remaining_reminders}</p>
                    <div style="margin-top: var(--spacing-4);">
                        <button onclick="cancelReminder('${reminder.id}')" class="btn-secondary">
                            <i class="fas fa-times"></i> Cancel Reminder
                        </button>
                    </div>
                </div>
            `;
        }).join('');
        
        container.innerHTML = html;
    }
    
    document.getElementById('activeReminders').style.display = 'block';
}

// Cancel reminder
async function cancelReminder(reminderId) {
    if (!confirm('Are you sure you want to cancel this reminder?')) {
        return;
    }
    
    updateProgressBar(30);
    showLoading('Cancelling Reminder', 'Removing reminder from the system...');
    
    try {
        const response = await fetch(`/api/reminders/${reminderId}`, {
            method: 'DELETE'
        });
        
        const result = await response.json();
        
        if (response.ok && result.success) {
            updateProgressBar(80);
            showToast('Reminder cancelled successfully', 'success');
            // Reload reminders
            setTimeout(() => loadReminders(), 1000);
        } else {
            showError(result.error || 'Failed to cancel reminder', 'activeReminderContent');
        }
    } catch (error) {
        showError('Network error: ' + error.message, 'activeReminderContent');
    } finally {
        updateProgressBar(100);
        hideLoading();
    }
}

// Chat functionality
function sendChatMessage() {
    const input = document.getElementById('chatInput');
    const message = input.value.trim();
    
    if (!message) return;
    
    addChatMessage(message, 'user');
    input.value = '';
    
    // Simulate AI response
    setTimeout(() => {
        const responses = [
            "I'd be happy to help you with that! Let me analyze your question and provide relevant information about government services.",
            "Based on your question, I recommend checking the eligibility requirements first. Would you like me to guide you through the process?",
            "That's a great question! Government services can be complex, but I'm here to help simplify the process for you.",
            "I can help you find the right information. Let me search through the available government programs and services."
        ];
        const randomResponse = responses[Math.floor(Math.random() * responses.length)];
        addChatMessage(randomResponse, 'bot');
    }, 1000);
}

function sendSuggestion(suggestion) {
    document.getElementById('chatInput').value = suggestion;
    sendChatMessage();
}

function addChatMessage(message, sender) {
    const messagesContainer = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `chat-message ${sender}-message`;
    
    const avatar = sender === 'bot' ? '<i class="fas fa-robot"></i>' : '<i class="fas fa-user"></i>';
    
    messageDiv.innerHTML = `
        <div class="message-avatar">
            ${avatar}
        </div>
        <div class="message-content">
            <p>${message}</p>
        </div>
    `;
    
    messagesContainer.appendChild(messageDiv);
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

// Enter key support for chat
document.addEventListener('DOMContentLoaded', function() {
    // Set minimum date for deadline picker to today
    const today = new Date().toISOString().split('T')[0];
    document.getElementById('deadlineDate').setAttribute('min', today);
    
    // Chat input enter key support
    document.getElementById('chatInput').addEventListener('keypress', function(e) {
        if (e.key === 'Enter') {
            sendChatMessage();
        }
    });
    
    // Initialize status
    updateStatusIndicator('Ready');
    
    // Add smooth scrolling for service cards
    document.querySelectorAll('.service-card').forEach(card => {
        card.addEventListener('click', function() {
            setTimeout(() => {
                window.scrollTo({
                    top: 0,
                    behavior: 'smooth'
                });
            }, 100);
        });
    });
    
    console.log('🚀 Government Service Navigator initialized with modern UI/UX');
    showToast('Welcome to Government Service Navigator!', 'success', 3000);
});