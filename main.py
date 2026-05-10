import os
import requests
from flask import Flask, request, jsonify
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

API_KEY = os.environ.get("GOOGLE_API_KEY")

@app.route("/places")
def places():
    query = request.args.get("query", "")
    limite = int(request.args.get("limite", 10))

    if not query:
        return jsonify({"error": "query obrigatório"}), 400

    if not API_KEY:
        return jsonify({"error": "GOOGLE_API_KEY não configurada no servidor"}), 500

    url = "https://maps.googleapis.com/maps/api/place/textsearch/json"
    params = {
        "query": query,
        "key": API_KEY,
        "language": "pt-BR"
    }

    try:
        resp = requests.get(url, params=params, timeout=10)
        data = resp.json()

        if data.get("status") == "REQUEST_DENIED":
            return jsonify({"error": "API Key inválida ou Places API não ativada"}), 403

        if data.get("status") == "OVER_QUERY_LIMIT":
            return jsonify({"error": "Limite da API atingido"}), 429

        empresas = []
        for p in data.get("results", [])[:limite]:
            empresas.append({
                "nome": p.get("name"),
                "endereco": p.get("formatted_address", ""),
                "telefone": p.get("formatted_phone_number"),
                "site": p.get("website"),
                "temSite": bool(p.get("website")),
                "rating": p.get("rating"),
                "avaliacoes": p.get("user_ratings_total", 0),
                "whatsapp": p.get("formatted_phone_number", "").replace(" ", "").replace("-", "").replace("(", "").replace(")", "") if p.get("formatted_phone_number") else None,
                "instagram": None,
                "email": None,
                "fonte": "places"
            })

        return jsonify({"empresas": empresas, "total": len(empresas)})

    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/health")
def health():
    return jsonify({"status": "ok", "message": "Prospecta API rodando!"})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
