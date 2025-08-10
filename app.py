from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import sqlite3
import os
import pandas as pd

app = Flask(__name__)
CORS(app)  # Enable CORS if frontend is hosted separately

DB_PATH = 'titles.db'


# ----------- Database Setup -----------
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS meta_titles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL
        )
    ''')
    conn.commit()
    conn.close()


init_db()


# ----------- Routes -----------

@app.route('/')
def home():
    return render_template('index.html')


@app.route('/titles', methods=['GET'])
def get_titles():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('SELECT id, title FROM meta_titles')
    data = [{'id': row[0], 'title': row[1]} for row in c.fetchall()]
    conn.close()
    return jsonify(data)


@app.route('/titles', methods=['POST'])
def add_title():
    data = request.json
    title = data.get('title', '').strip()
    if title:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('INSERT INTO meta_titles (title) VALUES (?)', (title,))
        conn.commit()
        inserted_id = c.lastrowid
        conn.close()
        return jsonify({'id': inserted_id, 'title': title}), 201
    return jsonify({'error': 'Title is required'}), 400


@app.route('/titles/<int:title_id>', methods=['PUT'])
def update_title(title_id):
    data = request.json
    new_title = data.get('title', '').strip()
    if new_title:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute('UPDATE meta_titles SET title = ? WHERE id = ?', (new_title, title_id))
        conn.commit()
        conn.close()
        return jsonify({'id': title_id, 'title': new_title})
    return jsonify({'error': 'Title is required'}), 400


@app.route('/titles', methods=['DELETE'])
def delete_all_titles():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('DELETE FROM meta_titles')
    conn.commit()
    conn.close()
    return jsonify({'message': 'All titles deleted'})


@app.route('/download', methods=['GET'])
def download_excel():
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query('SELECT title FROM meta_titles', conn)
    conn.close()

    filename = 'meta_titles.xlsx'
    df.to_excel(filename, index=False)

    return send_file(filename, as_attachment=True)


if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)


