const form = document.getElementById("form");
const userId = document.getElementById("user-id");
const formTitle = document.getElementById("form-title");
const saveButton = document.getElementById("save-button");
const cancelButton = document.getElementById("cancel-button");
const passwordInput = document.getElementById("password");
const message = document.getElementById("message");
const usersBody = document.getElementById("users-body");

function showMessage(text, isError = false) {
    message.textContent = text;
    message.style.color = isError ? "#c62828" : "#64748b";
}

async function apiRequest(url, options = {}) {
    const response = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });

    if (!response.ok) {
        let errorText = `Request failed (${response.status})`;
        try {
            const body = await response.json();
            errorText = body.detail || errorText;
        } catch (_) {
            // Keep the status-based message if the response is not JSON.
        }
        throw new Error(errorText);
    }

    if (response.status === 204) {
        return null;
    }
    return response.json();
}

async function loadUsers() {
    usersBody.innerHTML = '<tr><td colspan="5">Loading...</td></tr>';
    try {
        const users = await apiRequest("/api/users");
        usersBody.innerHTML = "";

        if (users.length === 0) {
            usersBody.innerHTML = '<tr><td colspan="5">No users found.</td></tr>';
            return;
        }

        for (const user of users) {
            const row = document.createElement("tr");
            row.innerHTML = `
                <td>${user.id}</td>
                <td></td>
                <td></td>
                <td></td>
                <td>
                    <div class="row-actions">
                        <button type="button" data-action="edit" data-id="${user.id}">Edit</button>
                        <button type="button" class="danger" data-action="delete" data-id="${user.id}">Delete</button>
                    </div>
                </td>
            `;
            row.children[1].textContent = user.firstName;
            row.children[2].textContent = user.lastName;
            row.children[3].textContent = user.emailId;
            usersBody.appendChild(row);
        }
    } catch (error) {
        usersBody.innerHTML = '<tr><td colspan="5">Could not load users.</td></tr>';
        showMessage(error.message, true);
    }
}

function resetForm() {
    form.reset();
    userId.value = "";
    formTitle.textContent = "Add User";
    saveButton.textContent = "Create User";
    cancelButton.hidden = true;
    passwordInput.required = true;
    passwordInput.placeholder = "";
}

form.addEventListener("submit", async (event) => {
    event.preventDefault();

    const payload = {
        firstName: document.getElementById("firstName").value.trim(),
        lastName: document.getElementById("lastName").value.trim(),
        emailId: document.getElementById("emailId").value.trim(),
    };

    if (passwordInput.value) {
        payload.password = passwordInput.value;
    }

    const id = userId.value;
    try {
        if (id) {
            await apiRequest(`/api/users/${id}`, {
                method: "PATCH",
                body: JSON.stringify(payload),
            });
            showMessage("User updated.");
        } else {
            if (!payload.password) {
                showMessage("Password is required.", true);
                return;
            }
            await apiRequest("/api/users", {
                method: "POST",
                body: JSON.stringify(payload),
            });
            showMessage("User created.");
        }
        resetForm();
        await loadUsers();
    } catch (error) {
        showMessage(error.message, true);
    }
});

cancelButton.addEventListener("click", resetForm);
document.getElementById("refresh-button").addEventListener("click", loadUsers);

usersBody.addEventListener("click", async (event) => {
    const button = event.target.closest("button[data-action]");
    if (!button) {
        return;
    }

    const id = button.dataset.id;
    const action = button.dataset.action;

    if (action === "delete") {
        if (!confirm("Delete this user?")) {
            return;
        }
        try {
            await apiRequest(`/api/users/${id}`, { method: "DELETE" });
            showMessage("User deleted.");
            await loadUsers();
        } catch (error) {
            showMessage(error.message, true);
        }
        return;
    }

    const row = button.closest("tr");
    userId.value = id;
    document.getElementById("firstName").value = row.children[1].textContent;
    document.getElementById("lastName").value = row.children[2].textContent;
    document.getElementById("emailId").value = row.children[3].textContent;
    passwordInput.value = "";
    passwordInput.required = false;
    passwordInput.placeholder = "Leave blank to keep current password";
    formTitle.textContent = "Edit User";
    saveButton.textContent = "Update User";
    cancelButton.hidden = false;
    document.getElementById("user-form").scrollIntoView({ behavior: "smooth" });
});

loadUsers();
