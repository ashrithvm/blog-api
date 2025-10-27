from datetime import datetime
import json
from flask import Flask, jsonify, request
from models import dict_from_row, get_db, init_db
from flask_cors import CORS

app=Flask(__name__)
CORS(app)

with app.app_context():
    init_db()

def validate_post_data(data):
    errors=[]
    if not data:
        return ['Request body is required']
    if 'title' not in data or not data['title'].strip():
        errors.append('Title is required')
    if 'content' not in data or not data['content'].strip():
        errors.append('Content is required')
    if 'category' not in data or not data['category'].strip():
        errors.append('Category is required')
    if 'tags' not in data:
        errors.append('Tags field is required')
    elif not isinstance(data['tags'],list):
        errors.append('Tags must be an array')
    elif len(data['tags'])==0:
        errors.append('At least one tag is required')
    return errors



@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status':'ok'}),200

@app.route('/posts/<int:post_id>', methods=['GET'])
def get_post(post_id):
    conn=get_db()
    cursor=conn.cursor()
    cursor.execute(
        'SELECT * FROM posts WHERE id=?',
        (post_id,)
    )
    row=cursor.fetchone()
    conn.close()
    if row is None:
        return jsonify({'error':'Post not found'}),404
    return jsonify(dict_from_row(row)),200

@app.route('/posts', methods=['GET'])
def get_all_posts():
    search_term=request.args.get('term','')
    conn=get_db()
    cursor=conn.cursor()
    if search_term:
        query='''
        SELECT * FROM posts
        WHERE title LIKE ? OR content LIKE ? OR category LIKE ?
        ORDER BY created_at DESC
        '''
        like_term=f'%{search_term}%'
        cursor.execute(query,(like_term,like_term,like_term))
    else:
        cursor.execute('''
        SELECT * FROM posts ORDER BY created_at DESC
        ''')
    rows=cursor.fetchall()
    conn.close()
    posts=[dict_from_row(row) for row in rows]
    return jsonify(posts),200

@app.route('/posts', methods=['POST'])
def create_post():
    data=request.get_json()
    errors=validate_post_data(data)
    if errors:
        return jsonify({'errors':errors}),400
    
    conn=get_db()
    cursor=conn.cursor()

    cursor.execute(
        '''
        INSERT INTO posts (title, content, category, tags, created_at, updated_at)
        VALUES (?,?,?,?,?,?)
        '''
        , (
            data['title'].strip(),
            data['content'].strip(),
            data['category'],
            json.dumps(data['tags']),
            datetime.utcnow().isoformat() + 'Z',
            datetime.utcnow().isoformat() + 'Z'
        )
    )
    post_id=cursor.lastrowid
    conn.commit()
    cursor.execute(
        'SELECT * FROM posts WHERE id=?',
        (post_id,)
    )
    row=cursor.fetchone()
    conn.close()
    return jsonify(dict_from_row(row)),201

@app.route('/posts/<int:post_id>', methods=['PUT'])
def update_post(post_id):
    data = request.get_json()
    
    errors = validate_post_data(data)
    if errors:
        return jsonify({'errors': errors}), 400
    
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id FROM posts WHERE id = ?', (post_id,))
    if cursor.fetchone() is None:
        conn.close()
        return jsonify({'error': 'Blog post not found'}), 404
    
    cursor.execute('''
        UPDATE posts 
        SET title = ?, content = ?, category = ?, tags = ?, updated_at = ?
        WHERE id = ?
    ''', (
        data['title'].strip(),
        data['content'].strip(),
        data['category'].strip(),
        json.dumps(data['tags']),
        datetime.utcnow().isoformat() + 'Z',
        post_id
    ))
    
    conn.commit()
    
    cursor.execute('SELECT * FROM posts WHERE id = ?', (post_id,))
    row = cursor.fetchone()
    conn.close()
    
    return jsonify(dict_from_row(row)), 200

@app.route('/posts/<int:post_id>', methods=['DELETE'])
def delete_post(post_id):
    conn=get_db()
    cursor=conn.cursor()

    cursor.execute('SELECT id FROM posts WHERE id=?',(post_id,))
    if cursor.fetchone() is None:
        conn.close()
        return jsonify({'error':'Post not found'}),404
    
    cursor.execute('DELETE FROM posts WHERE id=?',(post_id,))
    conn.commit()
    conn.close()
    return '',204

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Endpoint not found'}), 404

@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'error': 'Method not allowed'}), 405

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__=='__main__':
    app.run(debug=True, port=5000)