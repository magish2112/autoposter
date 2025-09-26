document.addEventListener("DOMContentLoaded", () => {
    const emailStep = document.getElementById("emailStep");
    const authStep = document.getElementById("authStep");
    const nextBtn = document.getElementById("nextBtn");
    const backBtn = document.getElementById("backBtn");
    const userEmailInput = document.getElementById("userEmail");
    const authPasswordInput = document.getElementById("authPassword");
    const confirmPasswordInput = document.getElementById("confirmPassword");
    const emailMessage = document.getElementById("emailMessage");
    const authMessage = document.getElementById("authMessage");
    const actionBtn = document.getElementById("actionBtn");
    const confirmPasswordDiv = document.getElementById("confirmPasswordDiv");

    let userEmail = "";
    let isUserExists = false;

    nextBtn.addEventListener("click", () => {
        userEmail = userEmailInput.value.trim();
        if (!userEmail) {
            emailMessage.textContent = "Введите email";
            return;
        }
        // Проверяем существование пользователя
        fetch(`http://localhost:5000/api/user_exists?email=${encodeURIComponent(userEmail)}`)
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    emailMessage.textContent = data.error;
                    return;
                }
                isUserExists = data.exists;
                emailStep.style.display = "none";
                authStep.style.display = "block";
                if (isUserExists) {
                    actionBtn.textContent = "Войти";
                    actionBtn.className = "btn btn-primary w-100";
                    // При входе не показываем подтверждение пароля
                    confirmPasswordDiv.style.display = "none";
                } else {
                    actionBtn.textContent = "Зарегистрироваться";
                    actionBtn.className = "btn btn-success w-100";
                    // При регистрации – показываем поле подтверждения пароля
                    confirmPasswordDiv.style.display = "block";
                }
            })
            .catch(err => {
                emailMessage.textContent = "Ошибка: " + err;
            });
    });

    actionBtn.addEventListener("click", () => {
        const password = authPasswordInput.value;
        if (!password) {
            authMessage.textContent = "Введите пароль";
            return;
        }
        // Если регистрация, проверяем подтверждение пароля
        if (!isUserExists) {
            const confirmPassword = confirmPasswordInput.value;
            if (password !== confirmPassword) {
                authMessage.textContent = "Пароли не совпадают";
                return;
            }
        }
        const endpoint = isUserExists ? "login" : "register";
        fetch(`http://localhost:5000/api/${endpoint}`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ email: userEmail, password: password })
        })
        .then(response => response.json())
        .then(data => {
            if (isUserExists) {
                if (data.token) {
                    localStorage.setItem("authToken", data.token);
                    window.location.href = "index.html";
                } else {
                    authMessage.textContent = data.error || "Ошибка входа";
                }
            } else { // Регистрация
                if (data.status === "user registered") {
                    authMessage.textContent = "Регистрация прошла успешно! Теперь войдите, используя ту же почту и пароль.";
                    // Переключаем форму на вход
                    isUserExists = true;
                    actionBtn.textContent = "Войти";
                    actionBtn.className = "btn btn-primary w-100";
                    confirmPasswordDiv.style.display = "none";
                    authPasswordInput.value = "";
                } else {
                    authMessage.textContent = data.error || "Ошибка регистрации";
                }
            }
        })
        .catch(err => {
            authMessage.textContent = "Ошибка: " + err;
        });
    });

    backBtn.addEventListener("click", () => {
        authStep.style.display = "none";
        emailStep.style.display = "block";
        emailMessage.textContent = "";
        authMessage.textContent = "";
        authPasswordInput.value = "";
        confirmPasswordInput.value = "";
    });
}); 