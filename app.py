from flask import Flask, render_template, request, redirect, session
from flask_mysqldb import MySQL
import os

app = Flask(__name__)

app.secret_key = os.environ.get("SECRET_KEY", "secret_key")

# MySQL Configuration
app.config["MYSQL_HOST"] = os.environ.get("MYSQL_HOST")
app.config["MYSQL_USER"] = os.environ.get("MYSQL_USER")
app.config["MYSQL_PASSWORD"] = os.environ.get("MYSQL_PASSWORD")
app.config["MYSQL_DB"] = os.environ.get("MYSQL_DB")
app.config["MYSQL_PORT"] = int(os.environ.get("MYSQL_PORT", 3306))

mysql = MySQL(app)


@app.route('/')
def index():
    return redirect('/login')

# ---------------- REGISTER ----------------
@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']

        if password != confirm_password:
            return render_template(
                'register.html',
                error="Passwords do not match"
            )

        cur = mysql.connection.cursor()

        cur.execute(
            "INSERT INTO users(name, email, password) VALUES(%s, %s, %s)",
            (name, email, password)
        )

        mysql.connection.commit()
        cur.close()

        return redirect('/login')

    return render_template('register.html')



# ---------------- LOGIN ----------------
@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        cur = mysql.connection.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s",
            (email,)
        )

        user = cur.fetchone()

        cur.close()

        # Check if user exists and password is correct
        if user and user[3] == password:

            session['email'] = email

            return redirect('/home')

        # If login fails
        return render_template(
            'login.html',
            error="Invalid Email or Password"
        )

    return render_template('login.html')

# ---------------- HOME----------------
@app.route('/home')
def home():

    if 'email' not in session:
        return redirect('/login')

    cur = mysql.connection.cursor()

    cur.execute(
        "SELECT * FROM users WHERE email=%s",
        (session['email'],)
    )

    user = cur.fetchone()

    cur.close()

    return render_template('home.html', user=user)


# ---------------- LOGOUT ----------------

@app.route('/logout')
def logout():

    session.pop('email', None)

    return redirect('/login')


if __name__ == '__main__':
    app.run(debug=True)