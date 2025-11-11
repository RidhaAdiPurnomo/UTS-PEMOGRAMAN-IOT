import json
from flask import Flask, jsonify, send_from_directory # <-- TAMBAHKAN send_from_directory
import mysql.connector 
from decimal import Decimal 

# 1. Inisialisasi aplikasi Flask
app = Flask(__name__)

# ---------------------------------------------------------------------
# Ganti dengan detail database Anda
# ---------------------------------------------------------------------
DB_CONFIG = {
    'host': 'localhost',      
    'user': 'root',           
    'password': '', 
    'database': 'iot_db'  
}
# ---------------------------------------------------------------------

# Helper function
def decimal_default(obj):
    if isinstance(obj, Decimal):
        return float(obj)
    raise TypeError

# ---------------------------------------------------------------------
# !! INI ADALAH RUTE UNTUK FRONTEND
# ---------------------------------------------------------------------
@app.route('/')
def serve_index():
    """
    Rute ini akan menyajikan file 'index.html' saat seseorang
    mengunjungi http://127.0.0.1:5000/
    """
    # Pastikan index.html ada di folder yang sama dengan backend.py
    return send_from_directory('.', 'index.html')
# ---------------------------------------------------------------------


# ---------------------------------------------------------------------
# Ini adalah rute API backend Anda yang sudah ada
# ---------------------------------------------------------------------
@app.route('/api/sensor_data')
def get_sensor_data():
    """
    Endpoint ini sekarang mengambil data dari Database MySQL
    dan memformatnya sesuai permintaan soal.
    """
    
    response_data = {}
    conn = None
    try:
        conn = mysql.connector.connect(**DB_CONFIG)
        cursor = conn.cursor(dictionary=True) 
        
        cursor.execute("SELECT MAX(suhu) as suhumax, MIN(suhu) as suhumin, AVG(suhu) as suhurata FROM data_sensor")
        agg_data = cursor.fetchone()
        
        response_data['suhumax'] = agg_data['suhumax']
        response_data['suhumin'] = agg_data['suhumin']
        response_data['suhurata'] = agg_data['suhurata'] 
        
        query_max_rows = """
            SELECT id, suhu, humidity, lux, timestamp 
            FROM data_sensor 
            WHERE suhu = (SELECT MAX(suhu) FROM data_sensor)
        """
        cursor.execute(query_max_rows)
        
        max_rows = cursor.fetchall() 
        
        nilai_list = []
        month_year_list = []
        
        for row in max_rows:
            nilai_list.append({
                "idx": row['id'],
                "suhun": row['suhu'],
                "humid": row['humidity'],
                "kecerahan": row['lux'],
                "timestamp": row['timestamp'].strftime('%Y-%m-%d %H:%M:%S') 
            })
            
            # Perbaikan untuk format tanggal Windows
            month_year_str = row['timestamp'].strftime('%#m-%Y') 
            
            month_year_obj = {"month_year": month_year_str}
            if month_year_obj not in month_year_list: 
                month_year_list.append(month_year_obj)

        response_data['nilai_suhu_max_humid_max'] = nilai_list
        response_data['month_year_max'] = month_year_list

        cursor.close()

    except mysql.connector.Error as err:
        print(f"Error: {err}")
        return jsonify({"error": str(err)}), 500
    finally:
        if conn and conn.is_connected():
            conn.close()
            
    return json.dumps(response_data, default=decimal_default), 200, {'ContentType':'application/json'}


# 4. Jalankan server
if __name__ == '__main__':
    print("Server backend (terhubung ke DB) berjalan di http://127.0.0.1:5000/api/sensor_data")
    print("Server frontend berjalan di http://127.0.0.1:5000/")
    app.run(debug=True, port=5000)