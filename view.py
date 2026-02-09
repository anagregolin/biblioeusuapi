from flask import Flask, jsonify, request
from main import app, con

@app.route('/livro', methods=['GET'])
def livro():
    try:
        cur = con.cursor()
        cur.execute("select id_livros, nome, autor, ano_publicacao FROM livros")
        livros = cur.fetchall()
        livros_list = []
        for livros in livros:
            livros_list.append({
                'id_livros':livros[0],
                'nome':livros[1],
                'autor':livros[2],
                'ano_publicacao':livros[3]
            })
        return jsonify(mensagem='lista de livros', livros=livros_list)

    except Exception as e:
        return jsonify(mensagem=f"Erro ao consultar banco de dados: {e}"), 500
    finally:
        cur.close()


@app.route('/criar_livros', methods=['POST'])
def criar_livro():
    data = request.get_json()

    nome = data.get('nome')
    autor = data.get('autor')
    ano_publicacao = data.get('ano_publicacao')

    try:
        cur = con.cursor()
        cur.execute("select 1 from livros where nome = ?", (nome,))
        if cur.fetchone():
            return jsonify({"error": "Livro já cadastrado"}), 400
        cur.execute("""INSERT INTO livros (nome, autor, ano_publicacao)
                   VALUES (?, ?, ?)""", (nome, autor, ano_publicacao))
        con.commit()
        return jsonify({
            'message': "Livro cadastrado com sucesso",
            'livros': {
                'nome': nome,
                'autor':autor,
                'ano_publicacao': ano_publicacao
                }
                }),201
    except Exception as e:
        return jsonify(mensagem=f"Erro ao cadastrar livro: {e}"), 500
    finally:
        cur.close()

@app.route('/editar_livro/<int:id>', methods=['PUT'])
def editar_livro(id):
    cur = con.cursor()
    cur.execute("""SELECT ID_LIVROS, NOME, AUTOR, ANO_PUBLICACAO 
                         FROM LIVROS 
                        WHERE ID_LIVROS = ?""", (id,))
    tem_livro = cur.fetchone()
    if not tem_livro:
            cur.close()
            return jsonify({"error": "Livro não encontrado"}), 404

    data = request.get_json()
    nome = data.get('nome')
    autor = data.get('autor')
    ano_publicacao = data.get('ano_publicacao')

    cur.execute("""UPDATE LIVROS SET NOME = ?, AUTOR = ?, ANO_PUBLICACAO = ?
                    WHERE ID_LIVROS = ?""", (nome, autor, ano_publicacao, id))
    con.commit()
    cur.close()

    return jsonify({"message": "Livro atualizado com sucesso",
                        'livro':
                            {
                            'id_livros': id,
                            'nome': nome,
                            'autor': autor,
                            'ano_publicacao': ano_publicacao
                             }
                        })


@app.route ('/deletar_livro/<int:id>', methods=['DELETE'])
def deletar_livro(id):
        cur = con.cursor()
        cur.execute("SELECT 1 FROM livros WHERE id_livros = ?", (id,))
        if not cur.fetchone():
            return jsonify({"error": "Livro não encontrado"}), 404
        cur.execute("DELETE FROM livros WHERE id_livros = ?", (id,))
        con.commit()
        return jsonify({"message": "Livro deletado com sucesso"})