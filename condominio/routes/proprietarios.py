import re
from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.proprietario import Proprietario
from models.unidade import Unidade
from validators.document_validator import DocumentValidatorContext, CPFValidator, CNPJValidator

proprietarios_bp = Blueprint('proprietarios', __name__, url_prefix='/proprietarios')


def _validar_email(email: str) -> bool:
    partes = email.split('@')
    if len(partes) != 2:
        return False
    return '.' in partes[1] and len(partes[1]) > 2


def _validar_documento(cpf_cnpj: str):
    # Seleciona a estrategia de validacao conforme a quantidade de digitos
    digitos = re.sub(r'[^0-9]', '', cpf_cnpj)
    if len(digitos) == 11:
        context = DocumentValidatorContext(CPFValidator())
    elif len(digitos) == 14:
        context = DocumentValidatorContext(CNPJValidator())
    else:
        return None, 'CPF deve ter 11 dígitos ou CNPJ deve ter 14 dígitos.'

    if not context.validate(cpf_cnpj):
        return None, 'CPF/CNPJ inválido. Verifique os dígitos informados.'

    return context, None


@proprietarios_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        nome = request.form.get('nome', '').strip()
        cpf_cnpj = request.form.get('cpf_cnpj', '').strip()
        email = request.form.get('email', '').strip()
        telefone = request.form.get('telefone', '').strip()

        if not all([nome, cpf_cnpj, email, telefone]):
            flash('Todos os campos são obrigatórios.', 'danger')
            return redirect(url_for('proprietarios.index'))

        if not _validar_email(email):
            flash('O e-mail informado não é válido (deve conter "@" e domínio).', 'danger')
            return redirect(url_for('proprietarios.index'))

        _, erro = _validar_documento(cpf_cnpj)
        if erro:
            flash(erro, 'danger')
            return redirect(url_for('proprietarios.index'))

        sucesso, mensagem = Proprietario.criar(nome, cpf_cnpj, email, telefone)
        flash(mensagem, 'success' if sucesso else 'danger')
        return redirect(url_for('proprietarios.index'))

    proprietarios = Proprietario.listar()
    return render_template('proprietarios/index.html', proprietarios=proprietarios)


@proprietarios_bp.route('/excluir/<int:proprietario_id>', methods=['POST'])
def excluir(proprietario_id):
    sucesso, mensagem = Proprietario.excluir(proprietario_id)
    flash(mensagem, 'success' if sucesso else 'danger')
    return redirect(url_for('proprietarios.index'))


@proprietarios_bp.route('/busca')
def busca():
    termo = request.args.get('termo', '').strip()
    resultados = []
    nao_encontrado = False

    if termo:
        linhas = Proprietario.buscar(termo)
        if not linhas:
            nao_encontrado = True
        else:
            agrupados = {}
            for r in linhas:
                pid = r['id']
                if pid not in agrupados:
                    agrupados[pid] = {
                        'id': pid,
                        'nome': r['nome'],
                        'cpf_cnpj': r['cpf_cnpj'],
                        'email': r['email'],
                        'telefone': r['telefone'],
                        'unidades': []
                    }
                if r['unidade_numero']:
                    agrupados[pid]['unidades'].append({
                        'bloco': r['bloco_identificador'],
                        'numero': r['unidade_numero']
                    })
            resultados = list(agrupados.values())

    return render_template(
        'proprietarios/busca.html',
        resultados=resultados,
        termo=termo,
        nao_encontrado=nao_encontrado
    )


@proprietarios_bp.route('/associar', methods=['GET', 'POST'])
def associar():
    if request.method == 'POST':
        proprietario_id = request.form.get('proprietario_id', '').strip()
        unidade_id = request.form.get('unidade_id', '').strip()

        if not proprietario_id or not unidade_id:
            flash('Selecione um proprietário e uma unidade.', 'danger')
            return redirect(url_for('proprietarios.associar'))

        prop = Proprietario.buscar_por_id(int(proprietario_id))
        unid = Unidade.buscar_por_id(int(unidade_id))

        if not prop or not unid:
            flash('Não foi possível registrar a associação', 'danger')
            return redirect(url_for('proprietarios.associar'))

        sucesso, mensagem = Proprietario.associar_unidade(
            int(proprietario_id), int(unidade_id)
        )
        flash(mensagem, 'success' if sucesso else 'danger')
        return redirect(url_for('proprietarios.associar'))

    proprietarios = Proprietario.listar()
    unidades = Unidade.listar()
    return render_template(
        'proprietarios/associar.html',
        proprietarios=proprietarios,
        unidades=unidades
    )
