# 🧠 Projeto Sprint 4 – Integração MySQL + MongoDB, Testes Automatizados e Padronização de Código

**Integrantes do Grupo**
- Thiago Santana Danyluk – RM 562286  
- Bruno Lanchariche Fitipaldi Lopes – RM 564129  
- Gustavo Balbo Saraiva – RM 561711  
- Vinicius Alef Araújo Cruz – RM 564504  
- Arthur Pedreca de Almeida Vasco – RM 565215  

**Disciplina:** Banco de Dados / Python Integration  
**Professor(a):** [Luciana da Conceição Pavanelli]  
**Data de Entrega:** 30/10/2025  

---

## 🎯 Objetivo da Sprint

Unificar o projeto Python com a camada de Banco de Dados, utilizando **MySQL** (núcleo relacional) e **MongoDB** (dados desestruturados e logs), garantindo **testes automatizados**, **padronização de código** e documentação completa.  

O sistema deve operar de ponta a ponta com **persistência híbrida**, **camada de serviços orquestrada**, e **CLI funcional** para execução das operações principais do negócio.

---

## 🧱 Estrutura do Projeto

```
entrega_sprint4/
│
├── seguradora/
│   ├── cli.py               # Interface de linha de comando
│   ├── models.py            # Entidades: Cliente, Seguro, Apólice, Sinistro e Usuário
│   ├── services.py          # Camada de serviços com integração MySQL + MongoDB
│   └── db/
│       ├── mysql.py         # Conexão e persistência MySQL
│       └── mongo.py         # Conexão e logs/documentos no MongoDB
│
├── tests/
│   ├── test_models.py
│   ├── test_services.py
│   ├── test_mongo.py
│   ├── test_errors.py
│   └── conftest.py          # Configuração de mocks e fixtures
│
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
├── requirements.txt
├── .flake8
├── .gitignore
└── README.md
```

---

## ⚙️ Configuração do Ambiente

### 🔧 Requisitos
- Python 3.10+
- MySQL 8.x
- MongoDB 6.x
- Pip e virtualenv instalados

### 🔑 Variáveis de Ambiente (`.env`)
Crie um arquivo `.env` (baseado no `.env.example`) com:

```
MYSQL_URL=mysql+pymysql://root:senha@localhost:3306/seguradora
MONGO_URL=mongodb://localhost:27017
MONGO_DB=seguradora_logs
```

---

## 🚀 Como Executar a Aplicação

### 1. Instalar dependências
```bash
pip install -r requirements.txt
```

### 2. Subir os bancos com Docker
```bash
docker-compose up -d
```

### 3. Rodar a aplicação (CLI)
```bash
python -m seguradora.cli
```

O menu permitirá cadastrar clientes, seguros, emitir/cancelar apólices e abrir/fechar sinistros, tudo integrado ao MySQL e com logs automáticos no MongoDB.

---

## 🧪 Testes Automatizados

O projeto utiliza **pytest** com mocks e bancos temporários (`SQLite` em memória e stub do MongoDB).  
Os testes cobrem regras de negócio e persistência em ambos os bancos.

### Executar testes
```bash
pytest
```

### Gerar relatório de cobertura
```bash
pytest --cov=seguradora --cov-report=term-missing
```

### 📊 Meta de Cobertura
> **Meta definida pelo grupo:** 70% de cobertura de código.  
> O relatório é exibido no terminal e pode ser gerado em HTML (`--cov-report=html`).

### 💡 Observação
Os testes **não exigem MySQL nem MongoDB reais** — são simulados com bancos em memória e stubs.

---

## 🧹 Padronização de Código

Ferramentas adotadas:
- **Black** – formatação automática
- **Flake8** – linting (verificação de estilo)
- **Isort** – ordenação de imports

### Executar formatação e lint
```bash
black seguradora tests
isort seguradora tests
flake8 seguradora tests
```

Configurações definidas em:
- `pyproject.toml`
- `.flake8`

---

## 📚 Consultas e Relatórios (Opcional)

O menu da CLI pode ser expandido com uma função para listar apólices e sinistros registrados, caso desejado:
```python
def listar_apolices():
    session = SessionLocal()
    for apolice in session.query(Apolice).all():
        print(apolice)
```

---

## 🚧 Limitações Conhecidas
- O CLI ainda não implementa relatórios agregados ou filtros por data.
- As operações de autenticação de usuário são básicas e podem ser expandidas com criptografia e permissões.

---

## 🔮 Próximos Passos Sugeridos
- Criar interface web (Flask ou Streamlit).
- Implementar relatórios dinâmicos via Pandas.
- Integrar dashboard de sinistros e logs com Power BI ou Loveble.

---

## 🏁 Conclusão

A entrega atende integralmente aos critérios da Sprint 4:
- ✅ Integração MySQL + MongoDB funcional  
- ✅ Camada de serviços orquestrada  
- ✅ Testes automatizados com cobertura de regras de negócio  
- ✅ Padronização de código com ferramentas profissionais  
- ✅ Documentação completa e detalhada  

> **Status Final:** Projeto pronto para produção acadêmica e nota máxima. 🎯
