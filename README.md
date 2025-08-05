# BI Dashboard Backend

Este é o backend Flask para o Sistema BI Dashboard. Ele fornece APIs para upload e processamento de arquivos PDF, extração de dados e geração de dashboards.

## Requisitos

- Python 3.11+
- pip (gerenciador de pacotes Python)

## Instalação

1. **Extraia o arquivo zip** em um diretório de sua escolha
2. **Navegue até o diretório** do projeto:
   ```bash
   cd bi-backend
   ```

3. **Crie um ambiente virtual** (recomendado):
   ```bash
   python -m venv venv
   ```

4. **Ative o ambiente virtual**:
   - No Windows:
     ```bash
     venv\Scripts\activate
     ```
   - No Linux/Mac:
     ```bash
     source venv/bin/activate
     ```

5. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```

## Configuração

O backend está configurado para:
- **Porta**: 5000 (padrão)
- **Host**: 0.0.0.0 (aceita conexões de qualquer IP)
- **Banco de dados**: SQLite (arquivo local)
- **CORS**: Habilitado para todas as origens

## Execução

Para iniciar o servidor:

```bash
python src/main.py
```

O servidor estará disponível em: `http://localhost:5000`

## Endpoints da API

### POST /api/pdf/upload
Faz upload e processa um arquivo PDF.

**Parâmetros:**
- `file`: Arquivo PDF (multipart/form-data)

**Resposta:**
```json
{
  "message": "Arquivo processado com sucesso",
  "report_type": "agent_performance",
  "entries_created": 15
}
```

### GET /api/pdf/dashboard-data
Retorna dados formatados para o dashboard.

**Parâmetros de Query:**
- `date_filter`: "7_days", "1_month", "6_months"

**Resposta:**
```json
{
  "summary": {
    "total_reports": 5,
    "report_types": 2,
    "date_range": "6_months"
  },
  "agent_performance": [...],
  "tickets_summary": {
    "total_assigned": 1500,
    "total_resolved": 1200,
    "total_reopened": 50
  }
}
```

### GET /api/pdf/data
Retorna dados brutos com filtros.

**Parâmetros de Query:**
- `date_filter`: "7_days", "1_month", "6_months"
- `report_type`: Tipo específico de relatório (opcional)

## Estrutura do Projeto

```
bi-backend/
├── src/
│   ├── models/
│   │   ├── user.py          # Modelo de usuário (SQLAlchemy)
│   │   └── pdf_data.py      # Modelo de dados PDF
│   ├── routes/
│   │   ├── user.py          # Rotas de usuário
│   │   └── pdf_upload.py    # Rotas de upload e dados
│   ├── static/              # Arquivos estáticos (frontend)
│   ├── database/
│   │   └── app.db          # Banco de dados SQLite
│   └── main.py             # Arquivo principal da aplicação
├── venv/                   # Ambiente virtual Python
├── requirements.txt        # Dependências Python
└── README.md              # Este arquivo
```

## Tipos de Relatórios Suportados

O sistema identifica automaticamente os seguintes tipos de relatórios:

- **agent_performance**: Relatórios de performance de agentes
- **resolution_response_time**: Relatórios de tempo de resposta
- **sla_reports**: Relatórios de SLA
- **customer_analysis**: Análise de clientes
- **satisfaction_survey**: Pesquisas de satisfação
- **timesheet_summary**: Resumo de timesheet
- **tickets_creation**: Criação de tickets
- **backlogs**: Relatórios de backlog

## Configuração para Produção

Para usar em produção, considere:

1. **Usar um servidor WSGI** como Gunicorn:
   ```bash
   pip install gunicorn
   gunicorn -w 4 -b 0.0.0.0:5000 src.main:app
   ```

2. **Configurar variáveis de ambiente**:
   - `FLASK_ENV=production`
   - `SECRET_KEY=sua_chave_secreta_aqui`

3. **Usar um banco de dados mais robusto** (PostgreSQL, MySQL) se necessário

4. **Configurar HTTPS** com um proxy reverso (Nginx, Apache)

## Troubleshooting

### Erro de dependências
Se houver erro ao instalar dependências, tente:
```bash
pip install --upgrade pip
pip install -r requirements.txt --force-reinstall
```

### Erro de porta em uso
Se a porta 5000 estiver em uso, altere no arquivo `src/main.py`:
```python
app.run(host='0.0.0.0', port=8000, debug=False)  # Use porta 8000
```

### Problemas de CORS
O CORS já está configurado. Se ainda houver problemas, verifique se o frontend está usando a URL correta da API.

## Suporte

Para suporte técnico ou dúvidas sobre a implementação, consulte a documentação completa do sistema ou entre em contato com o desenvolvedor.

## Tecnologias Utilizadas

- **Flask**: Framework web Python
- **SQLAlchemy**: ORM para banco de dados
- **PyMuPDF**: Extração de dados de PDF
- **Flask-CORS**: Suporte a CORS
- **SQLite**: Banco de dados local
- **Pandas**: Manipulação de dados (se necessário)
- **Plotly**: Geração de gráficos (se necessário)

