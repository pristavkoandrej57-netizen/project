FORKLY — сайт отзывов о ресторанах
Описание
Веб-приложение на Django, где пользователи добавляют рестораны, читают отзывы
других гостей и оставляют свои с оценкой от 1 до 5 звёзд.

Реализованные функции
Регистрация, вход, выход, смена пароля, сброс пароля по email
CRUD для ресторанов и отзывов (редактировать и удалять может только автор)
Валидация форм с понятными сообщениями об ошибках
Поиск по названию, адресу и описанию, фильтр по кухне, сортировка
Пагинация каталога (6 ресторанов на странице)
Загрузка фотографий ресторанов
Средний рейтинг ресторана и топ на главной странице
Один пользователь может оставить только один отзыв на ресторан
Адаптивная тёмная вёрстка на Bootstrap 5
Тесты, Docker и docker-compose

Технологии
Python, Django, SQLite, Bootstrap 5, Docker

Команда
Pristavko — backend (модели, логика, формы, маршруты, регистрация)
Sahashik — frontend (шаблоны, стили, Bootstrap)
Golovach — тесты, Docker, документация

Установка и запуск локально
git clone https://github.com/pristavkoandrej57-netizen/project.git
cd project
py -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver

Сайт: http://127.0.0.1:8000/
Админка: http://127.0.0.1:8000/admin/ (там нужно добавить виды кухни).
Письма для сброса пароля выводятся в терминал, где запущен сервер.

Запуск через Docker
docker compose up --build

Создать администратора в контейнере:
docker compose exec web python manage.py createsuperuser


Запуск тестов
python manage.py test

или через Docker:
docker compose run --rm web python manage.py test


Известные ограничения
Поиск по кириллице в SQLite чувствителен к регистру символов.