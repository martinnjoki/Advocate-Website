from flask import Flask, render_template, request, redirect, flash, session
import psycopg2

app = Flask(__name__)

app.secret_key = "advocate_secret_key"

#postgresql conncetion
conn = psycopg2.connect(
    host = "localhost",
    database = "advocate_db",
    user = "postgres",
    password = "1234"

)

cur = conn.cursor()

#Homepage
@app.route('/')
def home():
    return render_template('index.html')

#About Page
@app.route('/about')
def about():
    return render_template('about.html')

#services page
@app.route('/services')
def services():
    return render_template('services.html')

#contact page
@app.route('/contact', methods=['GET', 'POST'])
def contact():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        appointment_date = request.form['date']
        service = request.form['service']
        message = request.form['message']


        cur.execute(
            """
            INSERT INTO contacts
            (name, email, phone, appointment_date, service, message)

            VALUES(%s, %s, %s, %s, %s, %s)
            """,

            (
                name,
                email,
                phone,
                appointment_date,
                service,
                message
            )
        )

        conn.commit()

        flash("Appointment booked successfully!", "success")

        return redirect('/contact')


    return render_template('contact.html')
#Admin Login
@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        cur.execute(
            """
            SELECT * FROM admin

            WHERE username=%s AND password=%s
            """,

            (username, password)
        )

        admin  = cur.fetchone()

        if admin:

            session['admin'] = username

            flash("Login successful!", "success")

            return redirect('/dashboard')

        else:

            flash("Invalid username or password", "danger")


    return render_template('admin_login.html')

# ================= DASHBOARD =================

@app.route('/dashboard')

def dashboard():

    if 'admin' not in session:

        return redirect('/admin-login')


    cur.execute(
        """
        SELECT * FROM contacts

        ORDER BY id DESC
        """
    )

    appointments = cur.fetchall()

    return render_template(
        'dashboard.html',
        appointments=appointments
    )



# ================= DELETE APPOINTMENT =================

@app.route('/delete/<int:id>')

def delete_appointment(id):

    if 'admin' not in session:

        return redirect('/admin-login')


    cur.execute(
        """
        DELETE FROM contacts

        WHERE id=%s
        """,

        (id,)
    )

    conn.commit()

    flash("Appointment deleted successfully", "success")

    return redirect('/dashboard')



# ================= LOGOUT =================

@app.route('/logout')

def logout():

    session.pop('admin', None)

    flash("Logged out successfully", "success")

    return redirect('/admin-login')

if __name__ == '__main__':
    app.run(debug=True)
    
