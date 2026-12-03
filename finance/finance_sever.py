#Khởi chạy Flask Server, port 5002

from flask import Flask
from app.routes import finance_bp

app = Flask(__name__)

app.register_blueprint(finance_bp)

if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5002,
        debug=True,
    )
    
#python finance_sever.py

