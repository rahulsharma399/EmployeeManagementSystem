from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime, date

app = Flask(__name__)
app.config['SECRET_KEY'] = 'dev-change-this-to-a-random-secret'  # change for production
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///employees.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# ---------- Models ----------
class Employee(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    department = db.Column(db.String(100))
    salary = db.Column(db.Float)
    hire_date = db.Column(db.Date, default=date.today)

    def __repr__(self):
        return f'<Employee {self.name}>'

# Create DB tables before first request
@app.before_first_request
def create_tables():
    db.create_all()

# ---------- Routes ----------
@app.route('/')
def index():
    employees = Employee.query.order_by(Employee.id.desc()).all()
    return render_template('index.html', employees=employees)

@app.route('/employee/add', methods=['GET', 'POST'])
def add_employee():
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        department = request.form.get('department', '').strip() or None
        salary = request.form.get('salary', '').strip() or None
        hire_date = request.form.get('hire_date', '').strip() or None

        if not name or not email:
            flash('Name and Email are required.', 'warning')
            return redirect(url_for('add_employee'))

        # check unique email
        if Employee.query.filter_by(email=email).first():
            flash('Email already exists. Use a different email.', 'danger')
            return redirect(url_for('add_employee'))

        salary_val = float(salary) if salary else None
        if hire_date:
            try:
                hire_date_val = datetime.strptime(hire_date, '%Y-%m-%d').date()
            except ValueError:
                flash('Hire date must be YYYY-MM-DD.', 'warning')
                return redirect(url_for('add_employee'))
        else:
            hire_date_val = None

        new_emp = Employee(
            name=name,
            email=email,
            department=department,
            salary=salary_val,
            hire_date=hire_date_val
        )
        db.session.add(new_emp)
        db.session.commit()
        flash('Employee added successfully!', 'success')
        return redirect(url_for('index'))

    return render_template('add_employee.html')

@app.route('/employee/<int:id>')
def view_employee(id):
    emp = Employee.query.get_or_404(id)
    return render_template('view_employee.html', emp=emp)

@app.route('/employee/<int:id>/edit', methods=['GET', 'POST'])
def edit_employee(id):
    emp = Employee.query.get_or_404(id)
    if request.method == 'POST':
        name = request.form.get('name', '').strip()
        email = request.form.get('email', '').strip()
        department = request.form.get('department', '').strip() or None
        salary = request.form.get('salary', '').strip() or None
        hire_date = request.form.get('hire_date', '').strip() or None

        if not name or not email:
            flash('Name and Email are required.', 'warning')
            return redirect(url_for('edit_employee', id=id))

        # unique email check excluding current employee
        existing = Employee.query.filter(Employee.email == email, Employee.id != id).first()
        if existing:
            flash('Email already in use by another employee.', 'danger')
            return redirect(url_for('edit_employee', id=id))

        emp.name = name
        emp.email = email
        emp.department = department
        emp.salary = float(salary) if salary else None
        if hire_date:
            try:
                emp.hire_date = datetime.strptime(hire_date, '%Y-%m-%d').date()
            except ValueError:
                flash('Hire date must be YYYY-MM-DD.', 'warning')
                return redirect(url_for('edit_employee', id=id))
        else:
            emp.hire_date = None

        db.session.commit()
        flash('Employee updated.', 'success')
        return redirect(url_for('index'))

    return render_template('edit_employee.html', emp=emp)

@app.route('/employee/<int:id>/delete', methods=['POST'])
def delete_employee(id):
    emp = Employee.query.get_or_404(id)
    db.session.delete(emp)
    db.session.commit()
    flash('Employee deleted.', 'info')
    return redirect(url_for('index'))

# ---------- Run ----------
if __name__ == '__main__':
    app.run(debug=True)
