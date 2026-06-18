# Givi Chat — Frontend

React-чатик для общения с агентом Givi.

## Требования

- Node.js 18+
- Запущенный бэкенд на `http://localhost:8000`

## Запуск

```bash
cd frontend

# установить зависимости (один раз)
npm install

# запустить dev-сервер
npm run dev
```

Откроется на `http://localhost:5173`.

Vite автоматически проксирует запросы `/chat/` на `http://localhost:8000`, поэтому CORS не мешает.

## Сборка для продакшена

```bash
npm run build
# статика появится в папке dist/
```
