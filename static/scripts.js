const title = document.getElementById("title");
const due = document.getElementById("due");
const priority = document.getElementById("priority");
const list = document.getElementById("list");
const filterSelect = document.getElementById("filter");
const total = document.getElementById("total");
const done = document.getElementById("done");
const pending = document.getElementById("pending");

// Load all tasks
async function loadTasks() {
    const res = await fetch("/tasks");
    let tasks = await res.json();

    const filter = filterSelect.value;
    if(filter === "active") tasks = tasks.filter(t => !t.completed);
    if(filter === "completed") tasks = tasks.filter(t => t.completed);

    total.innerText = tasks.length;
    done.innerText = tasks.filter(t => t.completed).length;
    pending.innerText = tasks.filter(t => !t.completed).length;

    list.innerHTML = "";

    tasks.forEach(t => {
        list.innerHTML += `
        <div class="task bg-white p-4 rounded shadow hover:shadow-lg transition ${t.completed ? "opacity-50" : ""}">
            <div class="flex justify-between items-center">
                <input type="checkbox" ${t.completed ? "checked" : ""} onchange="updateTask(event, ${t.id}, this.checked)">
                <input class="task-title ml-2 w-full text-lg font-medium ${t.completed ? 'line-through' : ''}" value="${t.title}" onchange="updateTask(event, ${t.id}, this.checked)">
                <button class="delete text-red-500 ml-2" onclick="deleteTask(event, ${t.id})">🗑️</button>
            </div>
            <div class="mt-2 flex justify-between items-center text-sm text-gray-500">
                <span class="badge px-2 py-1 rounded ${t.priority.toLowerCase() === 'high' ? 'bg-red-100 text-red-600' : t.priority.toLowerCase() === 'medium' ? 'bg-yellow-100 text-yellow-600' : 'bg-green-100 text-green-600'}">
                    ${t.priority}
                </span>
                <span>${t.created_at}</span>
            </div>
        </div>`;
    });
}

// Add new task
async function addTask() {
    if(title.value.trim() === "") return;
    await fetch("/tasks", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({title:title.value, due:due.value, priority:priority.value})
    });
    title.value=""; due.value="";
    loadTasks();
}

// Update task
async function updateTask(event, id, completed) {
    const el = event.target.closest(".task");
    const titleVal = el.querySelector(".task-title").value;
    const prio = el.querySelector(".badge").innerText;

    await fetch(`/tasks/${id}`, {
        method: "PUT",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({title:titleVal, completed, priority:prio})
    });
    loadTasks();
}

// Delete task
async function deleteTask(event, id) {
    event.stopPropagation(); // Prevent checkbox/input interference
    const res = await fetch(`/tasks/${id}`, {method:"DELETE"});
    if(res.ok) loadTasks();
    else alert("Failed to delete task");
}

// Load tasks on page load
loadTasks();
