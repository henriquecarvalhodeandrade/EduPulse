# Plano de Migração — Flask Jinja2 → Flask API + React

## Visão Geral

O objetivo é separar completamente o backend (Flask API REST) do frontend (React SPA),
mantendo o PostgreSQL e toda a lógica de negócio existente intacta.

---

## Estrutura de Pastas Proposta

```
edupulse/
├── backend/                   ← Pasta atual (app/, run.py, migrations/)
│   ├── app/
│   │   ├── __init__.py        ← Remover Jinja2/templates; manter extensões
│   │   ├── models.py          ← Sem alterações
│   │   ├── routes/
│   │   │   ├── api_routes.py  ← Expandir com todos os endpoints
│   │   │   ├── auth_routes.py ← Novo: /api/auth/login, /logout, /me
│   │   │   ├── aluno_routes.py← Novo: CRUD de alunos via JSON
│   │   │   ├── export_routes.py← Mover exportação CSV
│   │   │   ├── prediction_service.py ← Sem alterações
│   │   │   └── services.py    ← Sem alterações
│   │   └── (sem templates/)
│   ├── run.py
│   └── requirements.txt
│
└── frontend/                  ← Novo projeto React
    ├── src/
    │   ├── pages/
    │   │   ├── LoginPage.jsx
    │   │   ├── DashboardPage.jsx
    │   │   ├── AlunosPage.jsx
    │   │   ├── AdicionarAlunoPage.jsx
    │   │   ├── EditarAlunoPage.jsx
    │   │   └── ImportarPage.jsx
    │   ├── components/
    │   │   ├── Sidebar.jsx
    │   │   ├── RiscoBadge.jsx
    │   │   ├── charts/
    │   │   │   ├── StatusChart.jsx      ← Plotly React
    │   │   │   ├── EvasaoCursoChart.jsx
    │   │   │   ├── RiscoChart.jsx
    │   │   │   └── TrajetoriaChart.jsx
    │   ├── services/
    │   │   └── api.js          ← axios centralizado (baseURL, interceptors)
    │   ├── context/
    │   │   └── AuthContext.jsx ← Estado de login global
    │   └── App.jsx
    ├── package.json
    └── vite.config.js
```

---

## Endpoints REST a Criar/Ajustar no Backend

### Autenticação
| Método | Rota              | Descrição                        |
|--------|-------------------|----------------------------------|
| POST   | /api/auth/login   | Retorna JSON + seta cookie sessão|
| POST   | /api/auth/logout  | Limpa sessão                     |
| GET    | /api/auth/me      | Retorna usuário logado           |
| POST   | /api/auth/register| Cria novo usuário                |

### Alunos
| Método | Rota                    | Descrição                    |
|--------|-------------------------|------------------------------|
| GET    | /api/alunos             | Lista com paginação e filtros|
| POST   | /api/alunos             | Cria novo aluno              |
| GET    | /api/alunos/<id>        | Detalhe do aluno + risco     |
| PUT    | /api/alunos/<id>        | Atualiza aluno               |
| PATCH  | /api/alunos/<id>/status | Toggle status                |
| GET    | /api/alunos/exportar    | Download CSV                 |

### Importação
| Método | Rota             | Descrição                          |
|--------|------------------|------------------------------------|
| POST   | /api/importar    | Upload CSV, retorna resumo + erros |

### Dashboard (já existem, manter)
| Método | Rota                  | Descrição              |
|--------|-----------------------|------------------------|
| GET    | /api/dados_dashboard  | Dados para os charts   |
| GET    | /api/opcoes_filtro    | Opções dos dropdowns   |

### Turmas/Cursos
| Método | Rota         | Descrição                      |
|--------|--------------|--------------------------------|
| GET    | /api/turmas  | Lista turmas para formulários  |
| GET    | /api/cursos  | Lista cursos                   |

---

## Decisões Técnicas

### Autenticação
- Manter **sessão Flask com cookie httpOnly** — mais simples e seguro que JWT para este caso
- Configurar `SESSION_COOKIE_SAMESITE = 'Lax'` e `SESSION_COOKIE_HTTPONLY = True`
- No React: axios com `withCredentials: true`

### Gráficos
- Usar **react-plotly.js** — o backend já calcula e retorna os dados no formato Plotly via `/api/dados_dashboard`
- Zero reescrita da lógica de dados; só trocar a renderização

### CORS
- Instalar `flask-cors` no backend
- Em dev: permitir `http://localhost:5173` (Vite)
- Em prod: permitir apenas o domínio do frontend

### Build e Deploy
- Backend: `gunicorn` na porta 5000 (já configurado)
- Frontend: `vite build` → servido como estático, ou separado

---

## Ordem de Implementação Sugerida

1. **Criar endpoints de autenticação** (`/api/auth/*`) e testar com Postman/curl
2. **Criar endpoints de alunos** (CRUD via JSON)
3. **Criar endpoint de importação** (retornar JSON com erros)
4. **Iniciar projeto React** (Vite + React Router + axios)
5. **Implementar AuthContext + LoginPage**
6. **Implementar DashboardPage** (reaproveitar dados do `/api/dados_dashboard`)
7. **Implementar AlunosPage** com tabela e filtros
8. **Implementar formulários** (Adicionar/Editar Aluno)
9. **Implementar ImportarPage**
10. **Remover templates Jinja2** do backend

---

## O que NÃO muda

- `app/models.py` — modelos do banco intactos
- `app/routes/prediction_service.py` — lógica de predição intacta
- `app/routes/services.py` — camada de serviço intacta
- `migrations/` — histórico de migrações intacto
- PostgreSQL — banco intacto
