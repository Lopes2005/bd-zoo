#!/usr/bin/python3
# Copyright (c) BDist Development Team
# Distributed under the terms of the Modified BSD License.
import os
from logging.config import dictConfig

from flask import Flask, jsonify, request
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from psycopg.rows import namedtuple_row, dict_row
from psycopg_pool import ConnectionPool

dictConfig(
    {
        "version": 1,
        "formatters": {
            "default": {
                "format": "[%(asctime)s] %(levelname)s in %(module)s:%(lineno)s - %(funcName)20s(): %(message)s",
            }
        },
        "handlers": {
            "wsgi": {
                "class": "logging.StreamHandler",
                "stream": "ext://flask.logging.wsgi_errors_stream",
                "formatter": "default",
            }
        },
        "root": {"level": "INFO", "handlers": ["wsgi"]},
    }
)

RATELIMIT_STORAGE_URI = os.environ.get("RATELIMIT_STORAGE_URI", "memory://")

app = Flask(__name__)
app.config.from_prefixed_env()
log = app.logger
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri=RATELIMIT_STORAGE_URI,
)

# Use the DATABASE_URL environment variable if it exists, otherwise use the default.
# Use the format postgres://username:password@hostname/database_name to connect to the database.
DATABASE_URL = os.environ.get("DATABASE_URL", "postgres://app:app@postgres/app")

pool = ConnectionPool(
    conninfo=DATABASE_URL,
    kwargs={
        "autocommit": True,  # If True don’t start transactions automatically.
        "row_factory": namedtuple_row,
    },
    min_size=4,
    max_size=10,
    open=True,
    # check=ConnectionPool.check_connection,
    name="postgres_pool",
    timeout=5,
)


@app.route("/ping", methods=("GET",))
@limiter.exempt
def ping():
    log.debug("ping!")
    return jsonify({"message": "pong!", "status": "success"})



# Zoo API routes

@app.route("/zona/<int:zona_id>/", methods=("GET",))
def zona_index(zona_id):
    
    # Reuse a connection from the pool.
    with pool.connection() as conn:
        with conn.cursor(row_factory = dict_row) as cur:
            # Bind the requested zone ID.
            cur.execute(
                """
                SELECT 
                    r.id_recinto,
                    e.nome_cientifico,
                    e.nome_comum,
                    COUNT(a.id_animal) as numero_animais
                FROM recinto r
                JOIN animal a ON r.id_recinto = a.id_recinto
                JOIN especie e ON a.nome_cientifico = e.nome_cientifico
                WHERE r.id_zona = %(zona_id)s
                GROUP BY r.id_recinto, e.nome_cientifico, e.nome_comum
                ORDER BY r.id_recinto; 
                """,
                {"zona_id": zona_id}
            )
            recintos = cur.fetchall()
    
    return jsonify(recintos), 200



@app.route("/recinto/<int:id_recinto>/voto/<int:bid>/", methods=("POST",))
def recinto_voto_save(id_recinto, bid):
    """Record a ticket vote for an enclosure."""

    with pool.connection() as conn:
        with conn.cursor() as cur:
            
            # Read the ticket's voting status.
            cur.execute(
                "SELECT votou FROM bilhete WHERE bid = %(bid)s;",
                {"bid": bid}
            )
            bilhete = cur.fetchone()

            if bilhete is None:
                return jsonify({"message": "Erro: Bilhete não encontrado.", "status": "error"}), 404
            
            if bilhete.votou is True:
                return jsonify({"message": "Erro: Este bilhete já exerceu o seu voto.", "status": "error"}), 400


            # Match the enclosure's zone against the ticket's access records.
            cur.execute(
                """
                SELECT a.id_zona
                FROM acesso a
                JOIN recinto r ON a.id_zona = r.id_zona
                WHERE a.bid = %(bid)s AND r.id_recinto = %(id_recinto)s;
                """,
                {"bid": bid, "id_recinto": id_recinto}
            )
            tem_acesso = cur.fetchone()

            if tem_acesso is None:
                return jsonify({"message": "Erro: O bilhete não tem acesso à zona deste recinto.", "status": "error"}), 403


            try:
                with conn.transaction():
                    cur.execute(
                        "UPDATE bilhete SET votou = TRUE WHERE bid = %(bid)s;",
                        {"bid": bid}

                    )

                    cur.execute(
                        "UPDATE recinto SET votos = votos + 1 WHERE id_recinto = %(id_recinto)s;",
                        {"id_recinto": id_recinto}
                    )

            except Exception as e:
                # The transaction context rolls back both updates on failure.
                return jsonify({"message": f"Erro interno na base de dados: {str(e)}", "status": "error"}), 500
            
            else: 
                # Se não houve excepções, a transação faz COMMIT automaticamente 
                # Devolve-se a mensagem de sucesso
                return jsonify({"message": "Voto registado com sucesso!", "status": "success"}), 200


@app.route("/venda/", methods=("POST",))
def venda_save():
    """Create a sale, its tickets and the associated zone access records."""

    dados = request.get_json()
    if not dados:
        return jsonify({"message": "Erro: Corpo do pedido JSON não fornecido", "status": "error"}), 400
    
    nif_cliente = dados.get("nif_cliente") # Optional customer tax ID.
    lista_bilhetes = dados.get("bilhetes")

    if not lista_bilhetes or not isinstance(lista_bilhetes, list):
        return jsonify({"message": "Erro: É necessário uma lista de bilhetes válida.", "status": "error" }), 400

    preco_total_venda = 0.0
    resposta_bilhetes = []

    with pool.connection() as conn:
        with conn.cursor() as cur:
            try:
                # A sale and all of its tickets must succeed together (RI-4).
                with conn.transaction():

                    cur.execute(
                        """
                        INSERT INTO venda (data_hora, nif_cliente)
                        VALUES (NOW(), %(nif_cliente)s)
                        RETURNING no_venda;
                        """,
                        {"nif_cliente": nif_cliente}
                    )
                    no_venda = cur.fetchone().no_venda

                    for b in lista_bilhetes:
                        desconto = b.get("desconto", 0.00)
                        zonas = b.get("zonas")

                        if not zonas or not isinstance(zonas, list):
                            raise Exception("Cada bilhete incluído na venda tem de ter pelo menos acesso a uma zona.")
                        
                        cur.execute(
                            """
                            INSERT INTO bilhete (desconto, votou, no_venda)
                            VALUES (%(desconto)s, FALSE, %(no_venda)s)
                            RETURNING bid;
                            """,
                            {"desconto": desconto, "no_venda": no_venda}
                        )
                        bid = cur.fetchone().bid

                        # Look up all zone prices for the ticket in one query.

                        cur.execute(
                            """ 
                            SELECT id_zona, preco
                            FROM zona
                            WHERE id_zona = ANY(%(zonas)s);
                            """,
                            {"zonas": zonas}
                        )
                        zonas_bilhete = cur.fetchall()

                        # Compare distinct requested zones with the matches.
                        if len(zonas_bilhete) != len(set(zonas)):
                            raise Exception("Uma ou mais zonas fornecidas para compra do bilhete são inválidas")

                        preco_base_bilhete = 0.0

                        for z in zonas_bilhete:
                            cur.execute(
                                """
                                INSERT INTO acesso (bid, id_zona)
                                VALUES (%(bid)s, %(id_zona)s);
                                """,
                                {"bid": bid, "id_zona": z.id_zona}
                            )
                            preco_base_bilhete += float(z.preco)

                        preco_final_bilhete = round(preco_base_bilhete * (1.0 - float(desconto)), 2)

                        preco_total_venda += preco_final_bilhete

                        resposta_bilhetes.append({
                            "numero": bid,
                            "preco": preco_final_bilhete
                        })

            except Exception as e:
                return jsonify({"message": f"Erro ao processar a venda: {str(e)}", "status": "error"}), 500
            
            else:
                return jsonify({
                    "preco_total": round(preco_total_venda, 2),
                    "bilhetes": resposta_bilhetes,
                    "status": "success"
                }), 201


if __name__ == "__main__":
    app.run()