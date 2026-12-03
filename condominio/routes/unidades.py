from flask import Blueprint, render_template, request, redirect, url_for, flash
from models.unidade import Unidade
from models.bloco import Bloco

unidades_bp = Blueprint('unidades', __name__, url_prefix='/unidades')


@unidades_bp.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        numero = request.form.get('numero', '').strip()
        bloco_id = request.form.get('bloco_id', '').strip()

        if not numero:
            flash('O número da unidade é obrigatório.', 'danger')
            return redirect(url_for('unidades.index'))

        if not bloco_id:
            flash('É obrigatório selecionar um bloco.', 'danger')
            return redirect(url_for('unidades.index'))

        sucesso, mensagem = Unidade.criar(numero, int(bloco_id))
        flash(mensagem, 'success' if sucesso else 'danger')
        return redirect(url_for('unidades.index'))

    unidades = Unidade.listar()
    blocos = Bloco.listar()
    return render_template('unidades/index.html', unidades=unidades, blocos=blocos)



@unidades_bp.route('/excluir/<int:unidade_id>', methods=['POST'])
def excluir(unidade_id):
    sucesso, mensagem = Unidade.excluir(unidade_id)
    flash(mensagem, 'success' if sucesso else 'danger')
    return redirect(url_for('unidades.index'))
