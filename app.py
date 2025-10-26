from flask import Flask, jsonify
from models import init_db

app=Flask(__name__)

with app.app_context():
    init_db

@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status':'ok'}),200

if __name__=='__main__':
    app.run(debug=True, port=5000)