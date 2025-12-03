from flask import Flask, request, jsonify
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
import json
import os

# Создание Flask приложения
app = Flask(__name__)

# Настройка ограничителя запросов Flask-Limiter
limiter = Limiter(
    key_func=get_remote_address,
    app=app,
    default_limits=["100 per day"]
)

# Константы и глобальные переменные
data_file = "data.json"
data = {}

# Функция загрузки данных из файла при старте приложения
def load_data():
    global data
    if os.path.exists(data_file):
        with open(data_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

# Функция сохранения данных в файл
def save_data():
    with open(data_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2)

# Загрузка данных при запуске
load_data()

# Эндпоинт для сохранения ключа и значения
@app.route('/set', methods=['POST'])
@limiter.limit("10 per minute")  # Ограничение: 10 запросов в минуту для записи
def set_key():
    request_data = request.get_json()
    
    # Проверка наличия обязательного поля 'key'
    if not request_data or 'key' not in request_data:
        return jsonify({"error": "Key is required"}), 400
    
    key = request_data['key']
    value = request_data.get('value', '')
    
    data[key] = value
    # Сохранение в файл
    save_data()
    
    return jsonify({"success": True, "key": key, "value": value}), 201

# Эндпоинт для получения значения по ключу
@app.route('/get/<key>', methods=['GET'])
def get_key(key):
    if key in data:
        return jsonify({"key": key, "value": data[key]}), 200
    else:
        return jsonify({"error": "Key not found"}), 404

# Эндпоинт для удаления ключа
@app.route('/delete/<key>', methods=['DELETE'])
@limiter.limit("10 per minute")  # Ограничение: 10 запросов в минуту для удаления
def delete_key(key):
    if key in data:
        value = data.pop(key)
        save_data()  # Сохранение изменений в файл
        return jsonify({"success": True, "key": key, "deleted_value": value}), 200
    else:
        return jsonify({"error": "Key not found"}), 404

# Эндпоинт для проверки существования ключа
@app.route('/exists/<key>', methods=['GET'])
def exists_key(key):
    if key in data:
        exists = True
    else:
        exists = False
    return jsonify({"key": key, "exists": exists}), 200

# Эндпоинт для получения списка всех ключей
@app.route('/keys', methods=['GET'])
def get_keys():
    return jsonify({"keys": list(data.keys())}), 200

# Корневой эндпоинт с информацией об API
@app.route('/')
def index():
    return "Key-Value Storage is running"

# Запуск приложения
if __name__ == '__main__':
    app.run(debug=True)