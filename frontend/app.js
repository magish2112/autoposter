document.addEventListener("DOMContentLoaded", () => {
    const token = localStorage.getItem("authToken");
    if (!token) {
        window.location.href = "login.html";
        return;
    }

    const getAuthHeaders = () => {
        const headers = { "Content-Type": "application/json" };
        if (token) {
            headers["Authorization"] = "Bearer " + token;
        }
        return headers;
    };

    const publishedCountDiv = document.getElementById("publishedCount");
    const sourcesCountDiv = document.getElementById("sourcesCount");
    const uniqueSourcesCountDiv = document.getElementById("uniqueSourcesCount");
    const logsArea = document.getElementById("logsArea");

    const startBtn = document.getElementById("startBtn");
    const stopBtn = document.getElementById("stopBtn");
    const refreshStatusBtn = document.getElementById("refreshStatusBtn");
    const logoutBtn = document.getElementById("logoutBtn");

    const fetchStatus = () => {
        fetch("http://localhost:5000/api/status", { headers: getAuthHeaders() })
            .then(response => response.json())
            .then(data => {
                publishedCountDiv.textContent = data.publishedCount;
                logsArea.textContent = data.logs.join("\n");
                fetchStats();
            })
            .catch(err => console.error(err));
    };

    const fetchStats = () => {
        fetch("http://localhost:5000/api/stats", { headers: getAuthHeaders() })
            .then(response => response.json())
            .then(data => {
                sourcesCountDiv.textContent = data.sourcesCount;
                uniqueSourcesCountDiv.textContent = data.uniqueSourcesUsed;
                if (typeof updateChart === "function") {
                    updateChart(data.publishedCount, data.sourcesCount, data.uniqueSourcesUsed);
                }
            })
            .catch(err => console.error(err));
    };

    startBtn.addEventListener("click", () => {
        fetch("http://localhost:5000/api/run", {
            method: "POST",
            headers: getAuthHeaders()
        })
        .then(response => response.json())
        .then(data => {
            // Вывод сообщения о запуске
            document.getElementById("statusMessage").textContent = "Работа запущена";
            fetchStatus();
        })
        .catch(error => console.error(error));
    });

    stopBtn.addEventListener("click", () => {
        fetch("http://localhost:5000/api/stop", {
            method: "POST",
            headers: getAuthHeaders()
        })
        .then(response => response.json())
        .then(data => {
            // Вывод сообщения об остановке
            document.getElementById("statusMessage").textContent = "Работа остановлена";
            fetchStatus();
        })
        .catch(error => console.error(error));
    });

    refreshStatusBtn.addEventListener("click", fetchStatus);

    logoutBtn.addEventListener("click", (event) => {
        event.preventDefault();
        localStorage.removeItem("authToken");
        window.location.href = "login.html";
    });

    setInterval(fetchStatus, 5000);
    fetchStatus();

    // Обновляем отображение количества источников, полученных из файла sources.txt
    updateSourcesCount();
});

// Функция для обновления отображения количества источников.
// Запрашивает данные с эндпоинта /api/sources и обновляет соответствующий элемент.
function updateSourcesCount() {
    const sourcesCountElem = document.getElementById("sourcesCount");
    fetch("http://localhost:5000/api/sources", { headers: getAuthHeaders() })
        .then(response => response.json())
        .then(data => {
            if (data.count !== undefined) {
                sourcesCountElem.textContent = data.count;
            } else {
                sourcesCountElem.textContent = "0";
            }
        })
        .catch(error => {
            console.error("Ошибка при получении источников:", error);
            sourcesCountElem.textContent = "0";
        });
}

// Функция для получения статистики с сервера и обновления дашборда
function fetchStats() {
    fetch('/api/stats')
        .then(response => response.json())
        .then(data => {
            console.log("Статистика:", data);
            document.getElementById('sourcesCount').textContent = data.sourcesCount;
            document.getElementById('publishedCount').textContent = data.publishedCount;
            document.getElementById('uniqueSources').textContent = data.uniqueSourcesUsed;
        })
        .catch(error => console.error("Ошибка при получении статистики:", error));
}

// Периодически обновляем статистику (например, раз в 5 секунд)
setInterval(fetchStats, 5000);

// Загрузка статистики при старте
fetchStats(); 