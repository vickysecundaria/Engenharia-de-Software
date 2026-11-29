from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.bloco import Bloco

blocos_bp = Blueprint('blocos', __name__, url_prefix='/blocos')


@blocos_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        identificador = request.form.get('identificador', '').strip()

        if not identificador:
            flash('O identificador do bloco é obrigatório.', 'danger')
            return redirect(url_for('blocos.index'))

        sucesso, mensagem = Bloco.criar(identificador)
        flash(mensagem, 'success' if sucesso else 'danger')
        return redirect(url_for('blocos.index'))

    blocos = Bloco.listar()
    return render_template('blocos/index.html', blocos=blocos)


@blocos_bp.route('/excluir/<int:bloco_id>', methods=['POST'])
def excluir(bloco_id):
    sucesso, mensagem = Bloco.excluir(bloco_id)
    flash(mensagem, 'success' if sucesso else 'danger')
    return redirect(url_for('blocos.index'))


@blocos_bp.route('/<int:bloco_id>/unidades')
def ver_unidades(bloco_id):
    bloco = Bloco.buscar_por_id(bloco_id)
    if not bloco:
        flash('Bloco não encontrado.', 'danger')
        return redirect(url_for('blocos.index'))

    unidades = Bloco.listar_unidades(bloco_id)
    blocos = Bloco.listar()
    return render_template('blocos/unidades.html', bloco=bloco, unidades=unidades, blocos=blocos)
