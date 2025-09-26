document.addEventListener("DOMContentLoaded", () => {
  const settingsForm = document.getElementById("settingsForm");
  const settingsMessage = document.getElementById("settingsMessage");
  const sourceInput = document.getElementById("sourceInput");

  // Загружаем текущие настройки из localStorage
  const currentEmailNotif = localStorage.getItem("emailNotifications") || "enabled";
  const currentTheme = localStorage.getItem("theme") || "light";
  document.getElementById("settingEmailNotifications").value = currentEmailNotif;
  document.getElementById("settingTheme").value = currentTheme;

  // Загружаем текущие источники при открытии страницы
  fetch("http://localhost:5000/api/sources", {
    headers: {
      "Authorization": "Bearer " + localStorage.getItem("authToken")
    }
  })
  .then(response => response.json())
  .then(data => {
    if (data.sources) {
      sourceInput.value = data.sources.join("\n");
    }
  })
  .catch(error => {
    console.error("Ошибка при загрузке источников:", error);
    settingsMessage.textContent = "Ошибка при загрузке источников";
    settingsMessage.className = "text-danger";
  });

  settingsForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const emailNotifications = document.getElementById("settingEmailNotifications").value;
    const theme = document.getElementById("settingTheme").value;
    const sources = sourceInput.value.trim();

    // Сохраняем настройки в localStorage (либо можно отправить на сервер API)
    localStorage.setItem("emailNotifications", emailNotifications);
    localStorage.setItem("theme", theme);

    // Отправляем источники на сервер
    fetch("http://localhost:5000/api/sources", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": "Bearer " + localStorage.getItem("authToken")
      },
      body: JSON.stringify({ sources: sources })
    })
    .then(response => response.json())
    .then(data => {
      if (data.error) {
        throw new Error(data.error);
      }
      settingsMessage.textContent = "Настройки успешно сохранены!";
      settingsMessage.className = "text-success";
      setTimeout(() => {
        settingsMessage.textContent = "";
      }, 3000);
    })
    .catch(error => {
      console.error("Ошибка при сохранении источников:", error);
      settingsMessage.textContent = "Ошибка при сохранении источников";
      settingsMessage.className = "text-danger";
    });
  });
}); 