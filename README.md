Una vez clonado el proyecto se debe posicionar en la carpeta raiz rutas_transporte/

- Instalación de dependencias
Para la instalación de librerías necesarias (flask y dependencias de backend), crear un entorno virtual en la terminal:
    py -m venv venv
    .\venv\Scripts\activate

Posterior, se ejecuta el comando para instalar las dependencias:
    pip install -r requirements.txt

Por ultimo, se crea el archivo .env copiando .env.example

- Como Ejecutar Migraciones
Iniciar Apache y MySQL en XAMPP y dirigirse a http://localhost/phpmyadmin e importar backup.sql para restaurar de forma exacta la base de datos.

- Como correr el servidor 
Se dirige a la terminal una vez creados el entorno virtual se ejecuta el script directamente
      py app.py 
 y se accede de manera local al link ya sea de manera local en visual Studio Code http://127.0.0.1:5000
o  en el navedgador de preferencia en la direccion  http://192.168.0.109:5000
