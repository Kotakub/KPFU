document.addEventListener('DOMContentLoaded', function () {
    const authPopup = document.getElementById('authPopup');
    const closePopup = document.getElementById('closePopup');
    const loginButton = document.querySelector('.LoginButton');

    // Открытие всплывающего окна при нажатии на кнопку "Вход"
    loginButton.addEventListener('click', function () {
        authPopup.style.display = 'block';
    });

    // Закрытие всплывающего окна при нажатии на кнопку закрытия
    closePopup.addEventListener('click', function () {
        authPopup.style.display = 'none';
    });

    // Закрытие всплывающего окна при клике вне его
    window.addEventListener('click', function (event) {
        if (event.target === authPopup) {
            authPopup.style.display = 'none';
        }
    });

    // Обработка отправки формы (можно добавить свою логику)
    const authForm = document.getElementById('authForm');
    authForm.addEventListener('submit', function (event) {
        event.preventDefault();
        // Здесь можно добавить логику авторизации
        alert('Форма отправлена!');
        authPopup.style.display = 'none'; // Закрыть popup после отправки
    });
});