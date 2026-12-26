// Task Manager Frontend Application
// Handles API communication and UI interactions

const API_BASE = 'http://localhost:5000/api';

// DOM Elements
const taskForm = document.getElementById('task-form');
const taskTitle = document.getElementById('task-title');
const taskDescription = document.getElementById('task-description');
const taskPriority = document.getElementById('task-priority');
const taskDueDate = document.getElementById('task-due-date');
const tasksContainer = document.getElementById('tasks-container');
const filterButtons = document.querySelectorAll('.filters button');
const searchInput = document.getElementById('search-input');
const clearSearchBtn = document.getElementById('clear-search');
const darkToggleBtn = document.getElementById('dark-toggle');

// State
let currentFilter = 'all';
let searchQuery = '';
let editingTaskId = null;
let isDarkMode = false;

document.addEventListener('DOMContentLoaded', () => {
    loadTasks();
    updateStats();

    // Form event listener
    taskForm.addEventListener('submit', handleCreateTask);

    // Filter button event listeners
    filterButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            filterButtons.forEach(b => b.classList.remove('active'));
            btn.classList.add('active');
            const filterId = btn.id;

            if (filterId === 'filter-all') {
                currentFilter = 'all';
                loadTasks();
            } else if (filterId === 'filter-pending') {
                currentFilter = 'pending';
                loadTasks();
            } else if (filterId === 'filter-completed') {
                currentFilter = 'completed';
                loadTasks();
            } else if (filterId === 'filter-overdue') {
                currentFilter = 'overdue';
                loadTasks();
            }
        });
    });

    // Show overdue button if there are overdue tasks
    if (document.getElementById('filter-overdue')) {
        document.getElementById('filter-overdue').style.display = 'inline-block';
    }

    // Search functionality
    if (searchInput) {
        searchInput.addEventListener('input', (e) => {
            searchQuery = e.target.value.trim().toLowerCase();
            clearSearchBtn.style.display = searchQuery ? 'block' : 'none';
            loadTasks();
        });
    }

    if (clearSearchBtn) {
        clearSearchBtn.addEventListener('click', () => {
            searchInput.value = '';
            searchQuery = '';
            clearSearchBtn.style.display = 'none';
            loadTasks();
        });
    }

    // Dark mode toggle
    if (darkToggleBtn) {
        darkToggleBtn.addEventListener('click', toggleDarkMode);
        // Set initial icon
        updateDarkModeIcon();
    }

    // Load saved dark mode preference
    loadDarkModePreference();

    // Auto-focus on task title when page loads
    taskTitle.focus();
});

// Toggle dark mode
function toggleDarkMode() {
    isDarkMode = !isDarkMode;
    document.body.classList.toggle('dark-mode', isDarkMode);
    updateDarkModeIcon();

    // Save preference to localStorage
    localStorage.setItem('darkMode', isDarkMode ? 'true' : 'false');
}

function updateDarkModeIcon() {
    if (!darkToggleBtn) return;
    darkToggleBtn.textContent = isDarkMode ? '☀️' : '🌙';
}

// Load dark mode preference from localStorage
function loadDarkModePreference() {
    const saved = localStorage.getItem('darkMode');
    if (saved === 'true') {
        isDarkMode = true;
        document.body.classList.add('dark-mode');
        updateDarkModeIcon();
    }
}

// Load tasks from the API
async function loadTasks() {
    try {
        let url = `${API_BASE}/tasks`;

        // Apply filter to API request
        if (currentFilter === 'pending') {
            url += `?completed=false`;
        } else if (currentFilter === 'completed') {
            url += `?completed=true`;
        }

        const response = await fetch(url);
        let tasks = await response.json();

        // Apply search filter
        if (searchQuery) {
            tasks = tasks.filter(task =>
                (task.title && task.title.toLowerCase().includes(searchQuery)) ||
                (task.description && task.description.toLowerCase().includes(searchQuery))
            );
        }

        // Apply overdue filter client-side (API doesn't support it)
        if (currentFilter === 'overdue') {
            tasks = tasks.filter(task =>
                task.due_date && !task.completed && new Date(task.due_date) < new Date()
            );
        }

        renderTasks(tasks);
    } catch (error) {
        console.error('Error loading tasks:', error);
        showError('Failed to load tasks');
    }
}

// Render tasks to the DOM
function renderTasks(tasks) {
    if (tasks.length === 0) {
        tasksContainer.innerHTML = `
            <div class="empty-state">
                <div class="empty-icon">📋</div>
                <h3>No tasks found</h3>
                <p>${searchQuery ? 'No tasks match your search.' : 'Create a task above to get started!'}</p>
            </div>
        `;
        return;
    }

    // Sort tasks: high priority first, then by due date
    tasks.sort((a, b) => {
        if (a.priority !== b.priority) {
            return a.priority - b.priority;
        }
        if (a.due_date && b.due_date) {
            return new Date(a.due_date) - new Date(b.due_date);
        }
        return new Date(b.created_at) - new Date(a.created_at);
    });

    tasksContainer.innerHTML = tasks.map(task => {
        const isOverdue = task.due_date && !task.completed && new Date(task.due_date) < new Date();
        const taskClasses = `task-card ${(task.completed ? 'completed' : '') + (isOverdue ? ' overdue' : '')}`.trim();

        return `
        <div class="${taskClasses}" data-id="${task.id}">
            <div class="task-checkbox ${task.completed ? 'checked' : ''}" onclick="toggleTask(${task.id}, ${task.completed})"></div>
            <div class="task-content" onclick="openEditModal(${task.id})">
                <div class="task-title">${escapeHtml(task.title)}</div>
                ${task.description ? `<div class="task-description">${escapeHtml(task.description)}</div>` : ''}
                <div class="task-meta">
                    <span class="priority-badge priority-${getPriorityClass(task.priority)}">${getPriorityText(task.priority)}</span>
                    ${task.due_date ? `<span class="due-date ${isOverdue ? 'overdue' : ''}">Due: ${formatDate(task.due_date)}</span>` : ''}
                    <span class="created-at">${formatDate(task.created_at)}</span>
                </div>
            </div>
            <div class="task-actions">
                <button class="edit-btn" onclick="event.stopPropagation(); openEditModal(${task.id})">✏️</button>
                <button class="delete-btn" onclick="event.stopPropagation(); deleteTask(${task.id})">🗑️</button>
            </div>
        </div>
    `;
    }).join('');

    // Add drag-over styling
    tasksContainer.addEventListener('dragover', (e) => {
        e.preventDefault();
        tasksContainer.classList.add('dragover');
    });

    tasksContainer.addEventListener('dragleave', () => {
        tasksContainer.classList.remove('dragover');
    });
}

// Create a new task
async function handleCreateTask(e) {
    e.preventDefault();

    const title = taskTitle.value.trim();
    if (!title) return;

    const task = {
        title: title,
        description: taskDescription.value.trim() || '',
        priority: parseInt(taskPriority.value) || 2,
        due_date: taskDueDate.value || null
    };

    // Show loading state
    const btnText = document.getElementById('btn-text');
    const btnLoading = document.getElementById('btn-loading');
    btnText.style.display = 'none';
    btnLoading.style.display = 'inline';

    try {
        const response = await fetch(`${API_BASE}/tasks`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(task)
        });

        if (response.ok) {
            taskForm.reset();
            taskDueDate.value = '';
            loadTasks();
            updateStats();
            showSuccess('Task added successfully');
            // Hide loading state
            btnText.style.display = 'inline';
            btnLoading.style.display = 'none';
        } else {
            throw new Error('Failed to create task');
        }
    } catch (error) {
        console.error('Error creating task:', error);
        showError('Failed to create task');
        // Hide loading state
        btnText.style.display = 'inline';
        btnLoading.style.display = 'none';
    }
}

// Toggle task completion
async function toggleTask(id, completed) {
    try {
        const response = await fetch(`${API_BASE}/tasks/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ completed: !completed })
        });

        if (response.ok) {
            loadTasks();
            updateStats();
            showSuccess(!completed ? 'Task completed!' : 'Task marked as pending');
        } else {
            throw new Error('Failed to update task');
        }
    } catch (error) {
        console.error('Error updating task:', error);
        showError('Failed to update task');
    }
}

// Delete a task with confirmation
async function deleteTask(id) {
    if (!confirm('Are you sure you want to delete this task? This action cannot be undone.')) return;

    try {
        const response = await fetch(`${API_BASE}/tasks/${id}`, {
            method: 'DELETE'
        });

        if (response.ok) {
            loadTasks();
            updateStats();
            showSuccess('Task deleted');
        } else {
            throw new Error('Failed to delete task');
        }
    } catch (error) {
        console.error('Error deleting task:', error);
        showError('Failed to delete task');
    }
}

// Update task (called from edit modal)
async function updateTask(id, data) {
    try {
        const response = await fetch(`${API_BASE}/tasks/${id}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            loadTasks();
            updateStats();
            closeEditModal();
        } else {
            throw new Error('Failed to update task');
        }
    } catch (error) {
        console.error('Error updating task:', error);
        showError('Failed to update task');
    }
}

// Edit Modal
window.openEditModal = function(id) {
    editingTaskId = id;

    // Fetch the current task
    fetch(`${API_BASE}/tasks/${id}`)
        .then(response => response.json())
        .then(task => {
            // Create modal content
            const modal = document.createElement('div');
            modal.className = 'modal-overlay';
            modal.innerHTML = `
                <div class="modal">
                    <div class="modal-header">
                        <h3>Edit Task</h3>
                        <button class="modal-close" onclick="closeEditModal()">✕</button>
                    </div>
                    <div class="modal-body">
                        <input type="text" id="edit-title" value="${escapeHtml(task.title)}" placeholder="Task title">
                        <textarea id="edit-description" placeholder="Description">${task.description || ''}</textarea>
                        <select id="edit-priority">
                            <option value="1" ${task.priority === 1 ? 'selected' : ''}>🔴 High Priority</option>
                            <option value="2" ${task.priority === 2 ? 'selected' : ''}>📋 Medium Priority</option>
                            <option value="3" ${task.priority === 3 ? 'selected' : ''}>⚪ Low Priority</option>
                        </select>
                        <input type="date" id="edit-due-date" value="${task.due_date ? task.due_date.split('T')[0] : ''}">
                    </div>
                    <div class="modal-footer">
                        <button class="btn-cancel" onclick="closeEditModal()">Cancel</button>
                        <button class="btn-save" onclick="saveEdit()">Save Changes</button>
                    </div>
                </div>
            `;

            // Add CSS for modal
            if (!document.getElementById('modal-css')) {
                const style = document.createElement('style');
                style.id = 'modal-css';
                style.textContent = `
                    .modal-overlay {
                        position: fixed;
                        top: 0;
                        left: 0;
                        right: 0;
                        bottom: 0;
                        background: rgba(0, 0, 0, 0.5);
                        display: flex;
                        align-items: center;
                        justify-content: center;
                        z-index: 1000;
                        animation: fadeIn 0.2s ease-in;
                    }
                    @keyframes fadeIn {
                        from { opacity: 0; }
                        to { opacity: 1; }
                    }
                    .modal {
                        background: var(--card-bg);
                        border-radius: 12px;
                        padding: 0;
                        max-width: 420px;
                        width: 90%;
                        box-shadow: 0 10px 25px rgba(0, 0, 0, 0.15);
                        animation: scaleIn 0.2s ease-out;
                    }
                    @keyframes scaleIn {
                        from { transform: scale(0.9); opacity: 0; }
                        to { transform: scale(1); opacity: 1; }
                    }
                    .modal-header {
                        display: flex;
                        justify-content: space-between;
                        align-items: center;
                        padding: 20px 24px 16px;
                        border-bottom: 1px solid var(--border-color);
                    }
                    .modal-header h3 {
                        margin: 0;
                        font-size: 1.3rem;
                        color: var(--text-color);
                    }
                    .modal-close {
                        background: none;
                        border: none;
                        font-size: 1.5rem;
                        cursor: pointer;
                        padding: 0;
                        color: var(--text-muted);
                        transition: color 0.2s;
                    }
                    .modal-close:hover {
                        color: var(--text-color);
                    }
                    .modal-body {
                        padding: 0 24px 20px;
                    }
                    .modal-body input,
                    .modal-body textarea,
                    .modal-body select {
                        width: 100%;
                        padding: 12px;
                        margin-bottom: 12px;
                        border: 2px solid var(--border-color);
                        border-radius: 8px;
                        font-size: 1rem;
                        font-family: inherit;
                        transition: border-color 0.2s;
                        background: var(--card-bg);
                        color: var(--text-color);
                    }
                    .modal-body input:focus,
                    .modal-body textarea:focus,
                    .modal-body select:focus {
                        outline: none;
                        border-color: var(--primary-color);
                    }
                    .modal-body textarea {
                        min-height: 70px;
                        resize: vertical;
                    }
                    .modal-body::placeholder {
                        color: var(--text-muted);
                    }
                    .modal-footer {
                        display: flex;
                        gap: 12px;
                        padding: 16px 24px;
                        border-top: 1px solid var(--border-color);
                    }
                    .btn-cancel, .btn-save {
                        flex: 1;
                        padding: 12px;
                        border: none;
                        border-radius: 8px;
                        cursor: pointer;
                        font-weight: 500;
                        transition: all 0.2s;
                    }
                    .btn-cancel {
                        background: #e2e8f0;
                        color: #475569;
                    }
                    .dark-mode .btn-cancel {
                        background: #334155;
                        color: #cbd5e1;
                    }
                    .btn-cancel:hover {
                        background: #cbd5e1;
                    }
                    .dark-mode .btn-cancel:hover {
                        background: #475569;
                    }
                    .btn-save {
                        background: var(--primary-color);
                        color: white;
                    }
                    .btn-save:hover {
                        background: var(--primary-dark);
                    }
                `;
                document.head.appendChild(style);
            }

            document.body.appendChild(modal);
        })
        .catch(error => {
            console.error('Error loading task:', error);
            showError('Failed to load task');
        });
};

window.closeEditModal = function() {
    editingTaskId = null;
    const modal = document.querySelector('.modal-overlay');
    if (modal) {
        modal.remove();
    }
};

window.saveEdit = async function() {
    const title = document.getElementById('edit-title').value.trim();
    if (!title) {
        showError('Title is required');
        return;
    }

    const data = {
        title: title,
        description: document.getElementById('edit-description').value.trim() || '',
        priority: parseInt(document.getElementById('edit-priority').value) || 2,
        due_date: document.getElementById('edit-due-date').value || null
    };

    if (data.due_date) {
        data.due_date = data.due_date + 'T00:00:00';
    }

    try {
        const response = await fetch(`${API_BASE}/tasks/${editingTaskId}`, {
            method: 'PUT',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        if (response.ok) {
            closeEditModal();
            loadTasks();
            updateStats();
            showSuccess('Task updated successfully');
        } else {
            throw new Error('Failed to update task');
        }
    } catch (error) {
        console.error('Error updating task:', error);
        showError('Failed to update task');
    }
};

// Update stats counters
async function updateStats() {
    try {
        const response = await fetch(`${API_BASE}/tasks/count`);
        const data = await response.json();

        document.getElementById('total-count').textContent = `Total: ${data.total}`;
        document.getElementById('completed-count').textContent = `Completed: ${data.completed}`;
        document.getElementById('pending-count').textContent = `Pending: ${data.pending}`;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Utility functions
function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

function formatDate(dateString) {
    if (!dateString) return '';
    try {
        const date = new Date(dateString);
        const today = new Date();
        const tomorrow = new Date();
        tomorrow.setDate(tomorrow.getDate() + 1);

        if (date.toDateString() === today.toDateString()) {
            return 'Today';
        } else if (date.toDateString() === tomorrow.toDateString()) {
            return 'Tomorrow';
        }
        return date.toLocaleDateString();
    } catch (e) {
        return dateString;
    }
}

function getPriorityClass(priority) {
    switch (priority) {
        case 1: return 'high';
        case 3: return 'low';
        default: return 'medium';
    }
}

function getPriorityText(priority) {
    switch (priority) {
        case 1: return 'High';
        case 2: return 'Medium';
        case 3: return 'Low';
        default: return 'Normal';
    }
}

function showError(message) {
    // Create or update error notification
    let errorEl = document.getElementById('error-notification');
    if (!errorEl) {
        errorEl = document.createElement('div');
        errorEl.id = 'error-notification';
        errorEl.className = 'notification error';
        document.body.appendChild(errorEl);
    }

    errorEl.textContent = message;
    errorEl.className = 'notification error';
    errorEl.style.cssText = `
        position: fixed;
        left: 50%;
        bottom: 80px;
        transform: translateX(-50%);
        background: #fee2e2;
        color: #991b1b;
        padding: 16px 24px;
        border-radius: 12px;
        border: 1px solid #fecaca;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 2000;
        animation: slideIn 0.3s ease-out;
        text-align: center;
    `;

    setTimeout(() => {
        errorEl.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => errorEl.style.display = 'none', 300);
    }, 3000);
}

function showSuccess(message) {
    let successEl = document.getElementById('success-notification');
    if (!successEl) {
        successEl = document.createElement('div');
        successEl.id = 'success-notification';
        successEl.className = 'notification success';
        document.body.appendChild(successEl);
    }

    successEl.textContent = message;
    successEl.className = 'notification success';
    successEl.style.cssText = `
        position: fixed;
        left: 50%;
        bottom: 80px;
        transform: translateX(-50%);
        background: #dcfce7;
        color: #166534;
        padding: 16px 24px;
        border-radius: 12px;
        border: 1px solid #86efac;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
        z-index: 2000;
        animation: slideIn 0.3s ease-out;
        text-align: center;
    `;

    setTimeout(() => {
        successEl.style.animation = 'slideOut 0.3s ease-in';
        setTimeout(() => successEl.style.display = 'none', 300);
    }, 3000);
}

// Global functions for onclick handlers
window.toggleTask = toggleTask;
window.deleteTask = deleteTask;