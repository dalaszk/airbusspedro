import os
from datetime import datetime
from flask import Flask, send_from_directory, jsonify, request, session
from flask_cors import CORS

# Criar aplicação Flask
app = Flask(__name__, static_folder='src/static')
app.config['SECRET_KEY'] = 'airbus-secret-key-2025'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

# Configurar CORS
CORS(app, origins="*")

# Dados das vagas
MOCK_JOBS = [
    {
        "id": 1,
        "title": "Ingénieur Aérodynamique Senior",
        "location": "Toulouse",
        "department": "Ingénierie",
        "type": "CDI",
        "description": "Rejoignez notre équipe d'ingénierie aérodynamique pour développer les technologies de demain dans l'aviation commerciale.",
        "requirements": "Master en ingénierie aéronautique ou équivalent, minimum 5 ans d'expérience en aérodynamique.",
        "salary": "55,000 - 75,000 €"
    },
    {
        "id": 2,
        "title": "Technicien de Production A350",
        "location": "Toulouse",
        "department": "Production",
        "type": "CDI",
        "description": "Participez à l'assemblage final de l'A350, l'avion le plus moderne de notre flotte.",
        "requirements": "Formation technique (BTS, DUT) en aéronautique ou mécanique, expérience en assemblage industriel souhaitée.",
        "salary": "35,000 - 45,000 €"
    },
    {
        "id": 3,
        "title": "Spécialiste Cybersécurité",
        "location": "Paris",
        "department": "IT",
        "type": "CDI",
        "description": "Protégez nos systèmes critiques et développez notre stratégie de cybersécurité.",
        "requirements": "Master en cybersécurité ou informatique, certifications CISSP/CISM/CEH, expérience en SOC.",
        "salary": "60,000 - 80,000 €"
    },
    {
        "id": 4,
        "title": "Ingénieur Systèmes Satellites",
        "location": "Toulouse",
        "department": "Defence & Space",
        "type": "CDI",
        "description": "Concevez et développez les systèmes satellitaires de nouvelle génération.",
        "requirements": "Diplôme d'ingénieur en systèmes spatiaux ou électronique, 3-5 ans d'expérience dans le spatial.",
        "salary": "50,000 - 65,000 €"
    },
    {
        "id": 5,
        "title": "Responsable Qualité Helicopters",
        "location": "Marignane",
        "department": "Qualité",
        "type": "CDI",
        "description": "Assurez la qualité de nos hélicoptères civils et militaires.",
        "requirements": "Ingénieur qualité avec spécialisation aéronautique, 5+ ans d'expérience en qualité industrielle.",
        "salary": "45,000 - 60,000 €"
    },
    {
        "id": 6,
        "title": "Analyste Financier",
        "location": "Paris",
        "department": "Finance",
        "type": "CDI",
        "description": "Analysez les performances financières et supportez les décisions stratégiques de l'entreprise.",
        "requirements": "Master en finance, comptabilité ou contrôle de gestion, première expérience en analyse financière.",
        "salary": "40,000 - 50,000 €"
    },
    {
        "id": 7,
        "title": "Chef de Projet Innovation",
        "location": "Toulouse",
        "department": "R&D",
        "type": "CDI",
        "description": "Pilotez les projets d'innovation technologique et coordonnez les équipes R&D.",
        "requirements": "Ingénieur avec expérience en gestion de projet, certification PMP souhaitée.",
        "salary": "65,000 - 85,000 €"
    },
    {
        "id": 8,
        "title": "Mécanicien Maintenance Avions",
        "location": "Toulouse",
        "department": "Maintenance",
        "type": "CDI",
        "description": "Effectuez la maintenance préventive et corrective sur notre flotte d'avions.",
        "requirements": "Licence de mécanicien aéronautique (Part-66), expérience sur avions commerciaux.",
        "salary": "38,000 - 48,000 €"
    }
]

# Lista de candidaturas
APPLICATIONS = []

@app.route('/')
def index():
    return send_from_directory('src/static', 'index.html')

@app.route('/api/jobs')
def get_jobs():
    return jsonify(MOCK_JOBS)

@app.route('/api/applications', methods=['POST'])
def submit_application():
    try:
        if request.content_type and 'multipart/form-data' in request.content_type:
            data = request.form.to_dict()
            files = request.files
            
            # Validar campos obrigatórios - aceitar ambos os formatos
            required_fields = [
                ('firstName', 'first_name', 'Prénom'),
                ('lastName', 'last_name', 'Nom'),
                ('email', 'email', 'Email'),
                ('phone', 'phone', 'Téléphone')
            ]
            
            for field1, field2, label in required_fields:
                value = data.get(field1) or data.get(field2)
                if not value or str(value).strip() == '':
                    return jsonify({"error": f"Le champ {label} est requis"}), 400
            
            upload_dir = os.path.join('src', 'static', 'uploads')
            os.makedirs(upload_dir, exist_ok=True)
            
            file_paths = {}
            file_fields = ['document_front', 'document_back', 'address_proof']
            
            for field in file_fields:
                if field in files and files[field].filename:
                    file = files[field]
                    filename = f"{len(APPLICATIONS) + 1}_{field}_{file.filename}"
                    file_path = os.path.join(upload_dir, filename)
                    file.save(file_path)
                    file_paths[field] = filename
            
            application_id = len(APPLICATIONS) + 1
            application_data = {
                'id': application_id,
                'first_name': data.get('firstName') or data.get('first_name'),
                'last_name': data.get('lastName') or data.get('last_name'),
                'birth_date': data.get('birth_date', 'N/A'),
                'citizenship': data.get('citizenship', 'undefined'),
                'email': data.get('email'),
                'spi': data.get('spi', 'undefined'),
                'phone': data.get('phone'),
                'address': data.get('address', 'undefined'),
                'job_title': data.get('job_title', 'undefined'),
                'created_at': datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                'status': 'Nova',
                'files': file_paths
            }
            
            APPLICATIONS.append(application_data)
            
            return jsonify({
                "success": True,
                "message": "Candidatura enviada com sucesso!",
                "id": application_id
            }), 201
            
        else:
            data = request.get_json()
            
            required_fields = [
                ('firstName', 'first_name', 'Prénom'),
                ('lastName', 'last_name', 'Nom'),
                ('email', 'email', 'Email'),
                ('phone', 'phone', 'Téléphone')
            ]
            
            for field1, field2, label in required_fields:
                value = data.get(field1) or data.get(field2)
                if not value:
                    return jsonify({"error": f"Le champ {label} est requis"}), 400
            
            normalized_data = {}
            for key, value in data.items():
                if key == 'firstName':
                    normalized_data['first_name'] = value
                elif key == 'lastName':
                    normalized_data['last_name'] = value
                else:
                    normalized_data[key] = value
            
            application_id = len(APPLICATIONS) + 1
            normalized_data['id'] = application_id
            normalized_data['created_at'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            normalized_data['status'] = "Nova"
            normalized_data['files'] = {}
            
            APPLICATIONS.append(normalized_data)
            
            return jsonify({
                "success": True,
                "message": "Candidatura enviada com sucesso!",
                "id": application_id
            }), 201
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/login', methods=['POST'])
def admin_login():
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if username == 'admin' and password == 'admin123':
            session['admin_logged_in'] = True
            return jsonify({
                "success": True,
                "message": "Login realizado com sucesso!"
            }), 200
        else:
            return jsonify({
                "success": False,
                "message": "Credenciais inválidas"
            }), 401
            
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/admin/applications')
def get_applications():
    return jsonify(APPLICATIONS)

@app.route('/api/applications/<int:application_id>')
def get_application(application_id):
    try:
        application = None
        for app in APPLICATIONS:
            if app.get('id') == application_id:
                application = app
                break
        
        if application:
            return jsonify({
                "success": True,
                "application": application
            })
        else:
            return jsonify({
                "success": False,
                "message": "Candidatura não encontrada"
            }), 404
            
    except Exception as e:
        return jsonify({
            "success": False,
            "message": str(e)
        }), 500

@app.route('/api/admin/stats')
def get_stats():
    today = datetime.now().strftime("%Y-%m-%d")
    applications_today = len([app for app in APPLICATIONS if today in app.get('created_at', '')])
    
    return jsonify({
        "total_jobs": len(MOCK_JOBS),
        "total_applications": len(APPLICATIONS),
        "applications_today": applications_today,
        "departments": ["Ingénierie", "Production", "Support", "IT", "Finance"]
    })

@app.route('/api/download/<int:application_id>/<file_type>')
def download_file(application_id, file_type):
    try:
        application = None
        for app in APPLICATIONS:
            if app.get('id') == application_id:
                application = app
                break
        
        if not application:
            return jsonify({"error": "Candidatura não encontrada"}), 404
        
        files = application.get('files', {})
        if file_type not in files:
            return jsonify({"error": "Arquivo não encontrado"}), 404
        
        filename = files[file_type]
        upload_dir = os.path.join('src', 'static', 'uploads')
        
        return send_from_directory(upload_dir, filename, as_attachment=True)
        
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/admin-rh-airbus')
def admin_page():
    return send_from_directory('src/static', 'admin.html')

@app.route('/api/admin/check-auth')
def check_auth():
    return jsonify({"authenticated": session.get('admin_logged_in', False)})

@app.route('/api/admin/dashboard')
def admin_dashboard():
    return jsonify({"message": "Dashboard carregado"})

# Servir arquivos estáticos
@app.route('/<path:filename>')
def serve_static(filename):
    return send_from_directory('src/static', filename)

if __name__ == '__main__':
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

