# Condomínio G3

Sistema web para gestão de condomínio, desenvolvido por Carla Scodiero, Laís Lavoura, Larissa Pereira e Victória Furlan (Grupo 3)

O sistema permite cadastrar blocos, unidades e proprietários, associar um proprietário a uma unidade e consultar as unidades de cada proprietário.

## Funcionalidades

- **Blocos:** cadastro, listagem, exclusão e visualização das unidades de cada bloco.
- **Unidades:** cadastro vinculado a um bloco, listagem com status (vago ou ocupado) e exclusão.
- **Proprietários:** cadastro com validação de CPF/CNPJ e e-mail, listagem e exclusão.
- **Busca:** consulta de proprietário por nome ou CPF/CNPJ, mostrando as unidades associadas.
- **Associação:** vincula um proprietário a uma unidade, que passa a ficar ocupada.

Regras de exclusão: um bloco só pode ser excluído se não tiver unidades; uma unidade, se não tiver proprietário; e um proprietário, se não tiver unidades associadas.

## Tecnologias

- Python 3 e Flask
- MySQL (`mysql-connector-python`)
- Jinja2 e Bootstrap 5 nas telas
- `unittest` nos testes

## Estrutura

```
condominio/
├── app.py              # cria a aplicação Flask e registra as rotas
├── config.py           # configurações e leitura do arquivo .env
├── banco.sql           # script de criação do banco
├── models/             # acesso ao banco (Bloco, Unidade, Proprietario, Pessoa)
├── routes/             # rotas de cada módulo (blueprints)
├── validators/         # validação de CPF e CNPJ
├── templates/          # páginas HTML
└── tests/              # testes unitários
```

## Decisões de projeto

- **Strategy (GoF):** a validação de documento fica em `validators/document_validator.py`. `CPFValidator` e `CNPJValidator` implementam a mesma interface (`DocumentValidator`), e o `DocumentValidatorContext` escolhe qual usar conforme a quantidade de dígitos.
- **Interface `Pessoa`:** `models/pessoa.py` define os métodos que toda pessoa do sistema deve ter (nome, documento, e-mail e telefone). `Proprietario` implementa essa interface.
- **Banco de dados:** o número da unidade pode se repetir em blocos diferentes, mas não no mesmo bloco. Cada unidade tem no máximo um proprietário.

## Como rodar

### 1. Banco de dados

Com o MySQL instalado, execute o script de criação:

```
mysql -u root -p -e "source condominio/banco.sql"
```

### 2. Configuração

Crie o arquivo `condominio/.env` com os dados de acesso ao MySQL:

```
MYSQL_HOST=localhost
MYSQL_PORT=3306
MYSQL_USER=root
MYSQL_PASSWORD=sua_senha
MYSQL_DB=condominio
```

Esse arquivo está no `.gitignore` e não deve ser enviado ao repositório.

### 3. Dependências

Dentro da pasta `condominio`:

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

No Linux ou macOS, ative o ambiente com `source .venv/bin/activate`.

### 4. Executar

```
python app.py
```

Acesse `http://localhost:5000` no navegador.

## Testes

Dentro da pasta `condominio`:

```
python -m unittest tests.test_plan -v
```

Os testes não precisam do MySQL: o acesso ao banco é simulado com `unittest.mock`.

Atualmente, dois testes falham e apontam defeitos conhecidos:

- `test_criar_bloco_apenas_espacos`: o model `Bloco` aceita um identificador só com espaços (a tela já bloqueia esse caso).
- `test_email_sem_usuario_antes_arroba`: a validação de e-mail aceita endereços sem usuário antes do `@`, como `@gmail.com`.

## Equipe

| Integrante | User stories testadas |
|---|---|
| Carla Colletes | US4, US9 |
| Danielly Vieira | US6, US7 |
| Lais Lavoura | US4, US7, US9 |
| Larissa Pereira | US5, US6, US8 |
| Victoria Furlan | US5, US8 |
