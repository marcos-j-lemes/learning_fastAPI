// ============================================
// CONFIGURATION
// ============================================
const API_BASE = "http://localhost:8000/api/v1";

// ============================================
// HELPER FUNCTIONS
// ============================================

/**
 * Show status message (success or error)
 */
function showMessage(message, type = "success") {
    const el = document.getElementById("status-message");
    el.textContent = message;
    el.className = type;
    el.classList.remove("hidden");
    
    // Auto-hide after 3 seconds
    setTimeout(() => {
        el.classList.add("hidden");
    }, 3000);
}

/**
 * Make API request with error handling
 */
async function apiRequest(url, options = {}) {
    try {
        const response = await fetch(API_BASE + url, {
            headers: {
                "Content-Type": "application/json",
            },
            ...options
        });
        
        const data = await response.json();
        
        if (!response.ok) {
            // FastAPI returns error details in "detail"
            const errorMsg = data.detail || data.message || "Unknown error";
            throw new Error(errorMsg);
        }
        
        return data;
    } catch (error) {
        throw error;
    }
}

// ============================================
// CREATE ITEM
// ============================================
document.getElementById("create-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    // Get form values
    const name = document.getElementById("name").value;
    const description = document.getElementById("description").value || null;
    const price = parseFloat(document.getElementById("price").value);
    const category = document.getElementById("category").value || null;
    const tagsString = document.getElementById("tags").value;
    const tags = tagsString ? tagsString.split(",").map(t => t.trim()) : [];
    
    // Build request body (JSON)
    const body = {
        name,
        price,
        tags
    };
    
    // Only include optional fields if they have values
    if (description) body.description = description;
    if (category) body.category = category;
    
    try {
        // POST request with JSON body
        await apiRequest("/items/", {
            method: "POST",
            body: JSON.stringify(body)
        });
        
        showMessage("Item created successfully! ✅");
        document.getElementById("create-form").reset();
        loadItems();
    } catch (error) {
        showMessage("Error: " + error.message, "error");
    }
});

// ============================================
// LOAD ITEMS
// ============================================
async function loadItems() {
    const container = document.getElementById("items-list");
    container.innerHTML = "<p>Loading...</p>";
    
    try {
        // GET request - no body needed
        const data = await apiRequest("/items/?skip=0&limit=100");
        
        if (data.items.length === 0) {
            container.innerHTML = "<p class='empty'>No items yet. Create one above!</p>";
            return;
        }
        
        container.innerHTML = data.items.map(item => `
            <div class="item-card">
                <h3>${item.name}</h3>
                <div class="price">$${item.price.toFixed(2)}</div>
                ${item.description ? `<p>${item.description}</p>` : ""}
                ${item.category ? `<div class="meta">Category: ${item.category}</div>` : ""}
                ${item.tags.length > 0 ? `
                    <div class="tags">
                        ${item.tags.map(tag => `<span class="tag">${tag}</span>`).join("")}
                    </div>
                ` : ""}
                <div class="meta">ID: ${item.id} | Created: ${new Date(item.created_at).toLocaleString()}</div>
                <div class="actions">
                    <button class="btn btn-edit" onclick="openEditModal(${item.id})">Edit</button>
                    <button class="btn btn-danger" onclick="deleteItem(${item.id})">Delete</button>
                </div>
            </div>
        `).join("");
        
    } catch (error) {
        container.innerHTML = `<p class="error">Error loading items: ${error.message}</p>`;
    }
}

// ============================================
// DELETE ITEM
// ============================================
async function deleteItem(id) {
    if (!confirm("Are you sure you want to delete this item?")) {
        return;
    }
    
    try {
        await apiRequest(`/items/${id}`, {
            method: "DELETE"
        });
        
        showMessage("Item deleted! 🗑️");
        loadItems();
    } catch (error) {
        showMessage("Error: " + error.message, "error");
    }
}

// ============================================
// EDIT ITEM
// ============================================
let currentEditId = null;

function openEditModal(id) {
    currentEditId = id;
    document.getElementById("edit-modal").classList.remove("hidden");
    
    // Fetch current item data
    apiRequest(`/items/${id}`).then(item => {
        document.getElementById("edit-id").value = item.id;
        document.getElementById("edit-name").value = item.name;
        document.getElementById("edit-description").value = item.description || "";
        document.getElementById("edit-price").value = item.price;
        document.getElementById("edit-category").value = item.category || "";
    }).catch(error => {
        showMessage("Error: " + error.message, "error");
        closeEditModal();
    });
}

function closeEditModal() {
    document.getElementById("edit-modal").classList.add("hidden");
    currentEditId = null;
}

document.getElementById("edit-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    
    const body = {
        name: document.getElementById("edit-name").value,
        price: parseFloat(document.getElementById("edit-price").value),
        description: document.getElementById("edit-description").value || null,
        category: document.getElementById("edit-category").value || null
    };
    
    try {
        // PUT request with JSON body
        await apiRequest(`/items/${currentEditId}`, {
            method: "PUT",
            body: JSON.stringify(body)
        });
        
        showMessage("Item updated! ✏️");
        closeEditModal();
        loadItems();
    } catch (error) {
        showMessage("Error: " + error.message, "error");
    }
});

// ============================================
// LOAD ITEMS ON PAGE LOAD
// ============================================
loadItems();