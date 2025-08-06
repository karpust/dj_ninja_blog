Простой блог с использованием Django Ninja и Postgresql:

## Запуск проекта:
### 1. Клонировать репозиторий:
```shell
git clone https://github.com/karpust/dj_ninja_blog.git
```
### 2. Перейти в корень проекта (рядом с Makefile):
```shell
cd dj_ninja_blog
```
### 3. Создать .env по образцу .env.examlpe в корне проекта или использовать .env.examlpe с изменениями

### 4. Выполнить команду запуска проекта в корневой директории:
```shell
make up
```
Тестовое задание: backend блога на Django Ninja и django-ninja-jwt. 
Реализованы регистрация, аутентификация, CRUD для статей и комментариев с логикой доступа, админ-панель. Логирование(logging) и тесты (unittest, pytest-django) покрывают ключевой функционал. Проект dockerized с PostgreSQL через docker-compose.