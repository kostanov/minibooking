# Установка и запуск `main.py`

## 1) Установить `git` и `uv`

Проверьте, что `git` установлен:

```bash
git --version
```

Установите `uv` согласно [инструкции](https://github.com/astral-sh/uv/blob/main/README.md) для своей операционной системы:

Проверьте установку:

```bash
uv --version
```

## 2) Клонировать проект

```bash
git clone https://github.com/kostanov/minibooking.git
cd minibooking
```

## 3) Установить зависимости

```bash
uv sync
```

Эта команда создаст виртуальное окружение и установит зависимости из `pyproject.toml` и `uv.lock`.

## 4) Подготовить `.env`

Скопируйте `.env.example` в `.env`:

```bash
cp .env.example .env
```
Настройте переменную окружения POSTGRES_DSN в `.env`.:
```
POSTGRES_DSN=postgresql://пользователь:пароль@хост:порт/база_данных
```

## 5) Запустить `main.py`

```bash
uv run main.py
```

