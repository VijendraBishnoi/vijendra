from datetime import date

from flask import Flask, render_template, request, redirect, url_for,session
from mylib import *
from werkzeug.utils import secure_filename
import os
import time
myapp = Flask(__name__)
myapp.secret_key="my name is vijendra"
myapp.config['UPLOAD_FOLDER']='./static/photos'



@myapp.route("/")
def home():
    return render_template("welcome.html")



@myapp.route("/login", methods=['GET', 'POST'])
def login():
    if request.method == "POST":
        email = request.form['T1']
        password = request.form['T2']
        sql="select * from logindata where email='"+email+"' and password='"+password+"'"
        cur=create_connection()
        cur.execute(sql)
        n=cur.rowcount
        if n==1:
            data=cur.fetchone()
            ut=data[2]
            #create session
            session["email"]=email
            session["password"]=password
            session["usertype"]=ut
            #send to page
            if ut=="admin":
                return redirect(url_for('adminhome'))
            elif ut=="student":
                return redirect(url_for('studenthome'))
            elif ut=="accountant":
                return redirect(url_for('accountanthome'))
            else:
                return render_template("login.html",msg="contact to admin")
        else:
            return render_template("login.html",msg="Either Email or password is Incorrect")
    else:
        return render_template("login.html")




@myapp.route("/logout")
def logout():
    #remove session
    if "email" in session:
        session.pop("email",None)
        session.pop("usertype",None)
        return redirect(url_for("login"))
    else:
        return redirect(url_for("login"))



@myapp.route("/auth_error")
def auth_error():
    return render_template("AuthError.html")


@myapp.route("/adminhome")
def adminhome():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        e1=session["email"]
        if ut=="admin":
            data=getadmin(e1)
            return render_template("AdminHome.html",adm=data)
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/studenthome",methods=['GET','POST'])
def studenthome():
    if "usertype" in session:
        ut=session["usertype"]
        stem=session["email"]
        if ut =="student":

            sql="select * from studentdata where email='"+stem+"'"

            print(sql)
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            print(n)
            if (n==1):
                data=cur.fetchone()
                sql1 = "select * from student_course where st_id='" + stem + "'"
                cur.execute(sql1)
                courses=cur.fetchall()
                sql2="select * from fee_trans where st_id='" + stem + "'"
                cur.execute(sql2)
                trans=cur.fetchall()

                # paid_map and courses_due logic goes here

                total_fee=0
                total_paid=0
                total_due=0

                courses_due = []
                for c in courses:
                    st_course_id = c[0]
                    st_id=c[1]
                    fee=float(c[3])
                    total_fee = total_fee + fee
                    paid=get_paid_fee(st_course_id,st_id)
                    total_paid+=paid

                    due=fee-paid
                    courses_due.append(list(c)+[paid,due])
                total_due=total_fee-total_paid
                amt=[total_fee,total_paid,total_due]


                return render_template("StudentHome.html",record=data,courses=courses,feedata=trans,courses_due=courses_due,amt=amt)
            else:
                return render_template("StudentHome.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))



@myapp.route("/accountanthome")
def accountanthome():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        e1=session["email"]
        if ut=="accountant":
            data=getaccountant(e1)
            return render_template("AccountantHome.html",acc=data)
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/admin_reg",methods=['GET','POST'])
def admin_reg():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                name=request.form["T1"]
                address=request.form["T2"]
                contact=request.form["T3"]
                email=request.form["T4"]
                password=request.form["T5"]
                usertype = "admin"
                cur=create_connection()
                s1="insert into admindata values ('"+name+"','"+address+"','"+contact+"','"+email+"')"
                s2="insert into logindata values ('"+email+"','"+password+"','"+usertype+"')"
                msg=""
                try:
                    cur.execute(s1)
                    n1=cur.rowcount
                    cur.execute(s2)
                    n2=cur.rowcount
                    msg = "no data saved"
                    if n1 == 1 and n2 == 1:
                        msg = "data saved"
                    elif n1 == 1:
                        msg = "data saved but login not created"
                    elif n2 == 1:
                        msg ="only login is created"
                except pymysql.err.IntegrityError:
                    msg="Email already exists"

                return render_template("AdminReg.html",result=msg)
            else: #GET request
                return render_template("AdminReg.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))



@myapp.route("/accountant_reg",methods=['GET','POST'])
def accountant_reg():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                name=request.form["T1"]
                address=request.form["T2"]
                contact=request.form["T3"]
                joiningdate=request.form["T4"]
                email=request.form["T5"]
                password=request.form["T6"]
                usertype = "accountant"
                cur=create_connection()
                s1="insert into accountantdata values('"+name+"','"+address+"','"+contact+"','"+joiningdate+"','"+email+"')"
                s2="insert into logindata values ('"+email+"','"+password+"','"+usertype+"')"
                msg=""
                try:
                    cur.execute(s1)
                    n1=cur.rowcount
                    cur.execute(s2)
                    n2=cur.rowcount
                    msg = "no data saved"
                    if n1 == 1 and n2 == 1:
                        msg = "data saved"
                    elif n1 == 1:
                        msg = "data saved but login not created"
                    elif n2 == 1:
                        msg ="only login is created"
                except pymysql.err.IntegrityError:
                    msg="Email already exists"
                return render_template("AccountantReg.html",result=msg)
            else:
                return render_template("AccountantReg.html")

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))


@myapp.route("/show_admins",methods=['GET','POST'])
def show_admins():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            sql="select * from admindata"
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowAdmins.html",record=data)
            else:
                return render_template("ShowAdmins.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/show_accountants",methods=['GET','POST'])
def show_accountants():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            sql="select * from accountantdata"
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowAccountants.html",record=data)
            else:
                return render_template("ShowAccountants.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/edit_accountant",methods=['GET','POST'])
def edit_accountant():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                em=request.form["H1"]
                sql="select * from accountantdata where email='"+em+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n==1):
                    data=cur.fetchone()
                    return render_template("EditAccountant.html",record=data)
                else:
                    return render_template("EditAccountant.html",msg="no data found")

            else:
                return redirect(url_for("show_accountants"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/edit_accountant1",methods=['GET','POST'])
def edit_accountant1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                Name = request.form["T1"]
                Address = request.form["T2"]
                Contact = request.form["T3"]
                JoiningDate = request.form["T4"]
                Email = request.form["T5"]

                cur=create_connection()
                s1="update accountantdata set name='"+Name+"',address='"+Address+"',contact='"+Contact+"',joiningdate='"+JoiningDate+"'  where email='"+Email+"' "

                cur.execute(s1)
                n1=cur.rowcount
                if (n1==1):
                    return render_template("EditAccountant1.html",msg="Data Changes are Saved Successfully")
                else:
                    return render_template("EditAccountant1.html",msg="No Data Saved")
            else:
                return redirect(url_for("show_accountants"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))

@myapp.route("/delete_accountant",methods=['GET','POST'])
def delete_accountant():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                em=request.form["H2"]
                sql="select * from accountantdata where email='"+em+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n==1):
                    data=cur.fetchone()
                    return render_template("DeleteAccountant.html",record=data)
                else:
                    return render_template("DeleteAccountant.html",msg="No Data Found")
            else:
                return redirect(url_for("show_accountants"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_accountant1",methods=['GET','POST'])
def delete_accountant1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                em=request.form["H2"]
                cur=create_connection()
                s1="delete from accountantdata where email='"+em+"'"
                s2="delete from logindata where email='"+em+"'"
                cur.execute(s1)
                n1=cur.rowcount
                cur.execute(s2)
                n2=cur.rowcount
                if n1==1 and n2==1:
                    return render_template("DeleteAccountant1.html",msg="Data Deleted Successfully")
                else:
                    return render_template("DeleteAccountant1.html",msg="Data not Deleted")
            else:
                return redirect(url_for("show_accountants"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/admin_profile",methods=['GET','POST'])
def admin_profile():
    if "usertype" in session:
        ut=session["usertype"]
        e1=session['email']
        if ut =="admin":
            if request.method=="POST":
                name=request.form["T1"]
                address=request.form["T2"]
                contact=request.form["T3"]
                sql="update admindata set name='"+name+"',address='"+address+"',contact='"+contact+"'  where email='"+e1+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if n==1:
                    msg="Profile Updated Successfully"
                else:
                    msg="Profile not Updated Successfully"
                return render_template("AdminProfile.html",msg=msg)
            else:
                data=getadmin(e1)


                return render_template("AdminProfile.html",adm=data)
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))





@myapp.route("/admin_change_password",methods=['GET','POST'])
def admin_change_password():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                oldpass=request.form["H1"]
                password=request.form["H2"]
                em = session["email"]
                cur=create_connection()
                sql="update logindata set password='"+password+"' where email='"+em+"' and password='"+oldpass+"'"
                cur.execute(sql)
                n = cur.rowcount
                if n == 1:
                    data=cur.fetchone()
                    return render_template("AdminChangePassword.html",msg="Password Changed Successfully")
                else:
                    return render_template("AdminChangePassword.html",msg="No data found")
            else:
                return render_template("AdminChangePassword.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))



@myapp.route("/accountant_profile",methods=['GET','POST'])
def accountant_profile():
    if "usertype" in session:
        ut=session["usertype"]
        e1=session['email']
        if ut =="accountant":
            if request.method=="POST":
                name=request.form["T1"]
                address=request.form["T2"]
                contact=request.form["T3"]
                joiningdate=request.form["T4"]
                sql="update accountantdata set name='"+name+"',address='"+address+"',contact='"+contact+"',joiningdate='"+joiningdate+"'  where email='"+e1+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if n==1:
                    msg="Profile Updated Successfully"
                else:
                    msg="Profile not Updated Successfully"
                return render_template("AccountantProfile.html",msg=msg)
            else:
                data=getaccountant(e1)
                return render_template("AccountantProfile.html",acc=data)
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))



@myapp.route("/accountant_change_password",methods=['GET','POST'])
def accountant_change_password():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant":
            if request.method=="POST":
                oldpass=request.form["H1"]
                password=request.form["H2"]
                em = session["email"]
                cur=create_connection()
                sql="update logindata set password='"+password+"' where email='"+em+"' and password='"+oldpass+"'"
                cur.execute(sql)
                n = cur.rowcount
                if n == 1:
                    data=cur.fetchone()
                    return render_template("AccountantChangePassword.html",msg="Password Changed Successfully")
                else:
                    return render_template("AccountantChangePassword.html",msg="No data found")
            else:
                return render_template("AccountantChangePassword.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/student_reg",methods=['GET','POST'])
def student_reg():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant":
            if request.method=="POST":
                name=request.form["T1"]
                rollno=request.form["T2"]
                Class = request.form["T3"]
                address=request.form["T4"]
                contact=request.form["T5"]
                email=request.form["T6"]
                password=request.form["T7"]
                usertype = "student"
                cur=create_connection()
                s1="insert into studentdata values ('"+name+"','"+rollno+"','"+Class+"','"+address+"','"+contact+"','"+email+"')"
                s2="insert into logindata values ('"+email+"','"+password+"','"+usertype+"')"
                msg=""
                try:
                    cur.execute(s1)
                    n1=cur.rowcount
                    cur.execute(s2)
                    n2=cur.rowcount
                    msg = "no data saved"
                    if n1 == 1 and n2 == 1:
                        msg = "data saved"
                    elif n1 == 1:
                        msg = "data saved but login not created"
                    elif n2 == 1:
                        msg ="only login is created"
                except pymysql.err.IntegrityError:
                    msg="Email already exists"

                return render_template("StudentReg.html",result=msg)
            else: #GET request
                return render_template("StudentReg.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/show_students",methods=['GET','POST'])
def show_students():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant" :
            sql="select * from studentdata"
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowStudents.html",record=data)
            else:
                return render_template("ShowStudents.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/student_change_password",methods=['GET','POST'])
def student_change_password():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="student":
            if request.method=="POST":
                oldpass=request.form["H1"]
                password=request.form["H2"]
                em = session["email"]
                cur=create_connection()
                sql="update logindata set password='"+password+"' where email='"+em+"' and password='"+oldpass+"'"
                cur.execute(sql)
                n = cur.rowcount
                if n == 1:
                    data=cur.fetchone()
                    return render_template("StudentChangePassword.html",msg="Password Changed Successfully")
                else:
                    return render_template("StudentChangePassword.html",msg="No data found")
            else:
                return render_template("StudentChangePassword.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))





@myapp.route("/show_students_admin",methods=['GET','POST'])
def show_students_admin():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin" :
            sql="select * from studentdata"
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowStudentsAdmin.html",record=data)
            else:
                return render_template("ShowStudentsAdmin.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/edit_student",methods=['GET','POST'])
def edit_student():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant" :
            if request.method=="POST":
                em=request.form["H1"]
                sql="select * from studentdata where email='"+em+"'"
                print(sql)
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                print(n)
                if (n==1) :
                    data=cur.fetchone()
                    return render_template("EditStudent.html",record=data)
                else:
                    return render_template("EditStudent.html",msg="no data found")

            else:
                return redirect(url_for("show_students"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/edit_student1",methods=['GET','POST'])
def edit_student1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant":
            if request.method=="POST":
                Name = request.form["T1"]
                RollNo = request.form["T2"]
                Class = request.form["T3"]
                Address = request.form["T4"]
                Contact = request.form["T5"]

                Email = request.form["T6"]

                cur=create_connection()
                s1="update studentdata set name='"+Name+"',rollno='"+RollNo+"',class='"+Class+"',address='"+Address+"',contact='"+Contact+"'  where email='"+Email+"' "

                cur.execute(s1)
                n1=cur.rowcount
                if (n1==1):
                    return render_template("EditStudent1.html",msg="Data Changes are Saved Successfully")
                else:
                    return render_template("EditStudent1.html",msg="No Data Saved")
            else:
                return redirect(url_for("show_students"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))



@myapp.route("/edit_student_admin",methods=['GET','POST'])
def edit_student_admin():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin" :
            if request.method=="POST":
                em=request.form["H1"]
                sql="select * from studentdata where email='"+em+"'"
                print(sql)
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                print(n)
                if (n==1) :
                    data=cur.fetchone()
                    return render_template("EditStudentAdmin.html",record=data)
                else:
                    return render_template("EditStudentAdmin.html",msg="no data found")

            else:
                return redirect(url_for("show_students_admin"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/edit_student_admin1",methods=['GET','POST'])
def edit_student_admin1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                Name = request.form["T1"]
                RollNo = request.form["T2"]
                Class = request.form["T3"]
                Address = request.form["T4"]
                Contact = request.form["T5"]

                Email = request.form["T6"]

                cur=create_connection()
                s1="update studentdata set name='"+Name+"',rollno='"+RollNo+"',class='"+Class+"',address='"+Address+"',contact='"+Contact+"'  where email='"+Email+"' "

                cur.execute(s1)
                n1=cur.rowcount
                if (n1==1):
                    return render_template("EditStudentAdmin1.html",msg="Data Changes are Saved Successfully",email=Email)
                else:
                    return render_template("EditStudentAdmin1.html",msg="No Data Saved",email=Email)
            else:
                return redirect(url_for("show_students_admin"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))





@myapp.route("/delete_student",methods=['GET','POST'])
def delete_student():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant" :
            if request.method=="POST":
                em=request.form["H2"]
                sql="select * from studentdata where email='"+em+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n==1):
                    data=cur.fetchone()
                    return render_template("DeleteStudent.html",record=data)
                else:
                    return render_template("DeleteStudent.html",msg="No Data Found")
            else:
                return redirect(url_for("show_students"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_student1",methods=['GET','POST'])
def delete_student1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant" :
            if request.method=="POST":
                em=request.form["H2"]
                cur=create_connection()
                s1="delete from studentdata where email='"+em+"'"
                s2="delete from logindata where email='"+em+"'"
                cur.execute(s1)
                n1=cur.rowcount
                cur.execute(s2)
                n2=cur.rowcount
                if n1==1 and n2==1:
                    return render_template("DeleteStudent1.html",msg="Data Deleted Successfully")
                else:
                    return render_template("DeleteStudent1.html",msg="Data not Deleted")
            else:
                return redirect(url_for("show_students"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/delete_student_admin",methods=['GET','POST'])
def delete_student_admin():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin" :
            if request.method=="POST":
                em=request.form["H2"]

                sql="select * from studentdata where email='"+em+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n==1):
                    data=cur.fetchone()
                    return render_template("DeleteStudentAdmin.html",record=data,email=em)
                else:
                    return render_template("DeleteStudentAdmin.html",msg="No Data Found",email=em)
            else:
                return redirect(url_for("show_students_admin"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_student_admin1",methods=['GET','POST'])
def delete_student_admin1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin" :
            if request.method=="POST":
                em=request.form["H2"]
                cur=create_connection()
                s1="delete from studentdata where email='"+em+"'"
                s2="delete from logindata where email='"+em+"'"
                cur.execute(s1)
                n1=cur.rowcount
                cur.execute(s2)
                n2=cur.rowcount
                if n1==1 and n2==1:
                    return render_template("DeleteStudentAdmin1.html",msg="Data Deleted Successfully")
                else:
                    return render_template("DeleteStudentAdmin1.html",msg="Data not Deleted")
            else:
                return redirect(url_for("show_students_admin"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))






@myapp.route("/mastercourse_reg",methods=['GET','POST'])
def mastercourse_reg():
    #check the session
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                course_name=request.form["T1"]
                fee=request.form["T3"]
                duration=request.form["T2"]
                remark=request.form["T4"]


                cur=create_connection()
                s1="insert into course_master values ('"+course_name+"','"+fee+"','"+duration+"','"+remark+"')"

                msg=""
                try:
                    cur.execute(s1)
                    n1=cur.rowcount

                    msg = "no data saved"
                    if n1 == 1 :
                        msg = "data saved"
                    else :
                        msg = "Data not saved"

                except pymysql.err.IntegrityError:
                    msg="Email already exists"

                return render_template("MasterCourseReg.html",result=msg)
            else: #GET request
                return render_template("MasterCourseReg.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/show_mastercourse",methods=['GET','POST'])
def show_mastercourse():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            sql="select * from course_master"
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowMastercourse.html",record=data)
            else:
                return render_template("ShowMasterCourse.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/edit_mastercourse",methods=['GET','POST'])
def edit_mastercourse():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                cname=request.form["H1"]
                sql="select * from course_master where course_name='"+cname+"'"
                print(sql)
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                print(n)
                if n==1 :
                    data=cur.fetchone()
                    return render_template("EditMasterCourse.html",record=data)
                else:
                    return render_template("EditMasterCourse.html",msg="no data found")

            else:
                return redirect(url_for("show_mastercourse"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/edit_mastercourse1",methods=['GET','POST'])
def edit_mastercourse1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                CourseName = request.form["T1"]
                Fee = request.form["T2"]
                Duration = request.form["T3"]
                Remark = request.form["T4"]

                cur=create_connection()
                s1="update course_master set fee='"+Fee+"',duration='"+Duration+"',remark='"+Remark+"'  where course_name='"+CourseName+"'"

                cur.execute(s1)
                n1=cur.rowcount
                if (n1==1):
                    return render_template("EditMasterCourse1.html",msg="Data Changes are Saved Successfully")
                else:
                    return render_template("EditMasterCourse1.html",msg="No Data Saved")
            else:
                return redirect(url_for("show_mastercourse"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))



@myapp.route("/delete_mastercourse",methods=['GET','POST'])
def delete_mastercourse():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                cname=request.form["H2"]
                sql="select * from course_master where course_name='"+cname+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n==1):
                    data=cur.fetchone()
                    return render_template("DeleteMasterCourse.html",record=data)
                else:
                    return render_template("DeleteMasterCourse.html",msg="No Data Found")
            else:
                return redirect(url_for("show_mastercourse"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_mastercourse1",methods=['GET','POST'])
def delete_mastercourse1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                cname=request.form["H2"]
                cur=create_connection()
                s1="delete from course_master where course_name='"+cname+"'"

                cur.execute(s1)
                n=cur.rowcount


                if n==1:
                    return render_template("DeleteMasterCourse1.html",msg="Data Deleted Successfully")
                else:
                    return render_template("DeleteMasterCourse1.html",msg="Data not Deleted")
            else:
                return redirect(url_for("show_mastercourse"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/view_student",methods=['GET','POST'])
def view_student():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="accountant":
            stem=request.form["H1"]
            sql="select * from studentdata where email='"+stem+"'"

            print(sql)
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            print(n)
            if (n==1):
                data=cur.fetchone()
                sql1 = "select * from student_course where st_id='" + stem + "'"
                cur.execute(sql1)
                courses=cur.fetchall()
                sql2="select * from fee_trans where st_id='" + stem + "'"
                cur.execute(sql2)
                trans=cur.fetchall()

                # -->paid_map and courses_due logic goes here--->

                total_fee = 0
                total_paid = 0
                total_due = 0

                courses_due = []
                for c in courses:
                    st_course_id = c[0]
                    st_id = c[1]
                    fee = float(c[3])
                    total_fee = total_fee + fee
                    paid = get_paid_fee(st_course_id, st_id)
                    total_paid += paid

                    due = fee - paid
                    courses_due.append(list(c) + [paid, due])
                total_due = total_fee - total_paid
                amt = [total_fee, total_paid, total_due]

                return render_template("ViewStudent.html",record=data,courses=courses,feedata=trans,courses_due=courses_due,amt=amt)
            else:
                return render_template("ViewStudent.html",msg="no data found")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))



 
@myapp.route("/view_student_admin",methods=['GET','POST'])
def view_student_admin():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="admin":
            stem=request.form["H1"]
            sql="select * from studentdata where email='"+stem+"'"

            print(sql)
            cur=create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n==1):
                data=cur.fetchone()
                sql1 = "select * from student_course where st_id='" + stem + "'"
                cur.execute(sql1)
                courses=cur.fetchall()

                sql2="select * from fee_trans where st_id='" + stem + "'"
                cur.execute(sql2)
                trans=cur.fetchall()

                #-->paid_map and courses_due logic goes here--->

                total_fee=0
                total_paid=0
                total_due=0

                courses_due = []
                for c in courses:
                    st_course_id=c[0]
                    st_id=c[1]
                    fee=float(c[3])
                    total_fee =total_fee + fee
                    paid = get_paid_fee(st_course_id,st_id)
                    total_paid+=paid


                    due=fee - paid
                    courses_due.append(list(c)+[paid,due])
                total_due=total_fee - total_paid
                amt=[total_fee,total_paid,total_due]

                print(courses_due)






                return render_template("ViewStudentAdmin.html",record=data,courses=courses,feedata=trans,email=stem,courses_due=courses_due,amt=amt)
            else:
                return render_template("ViewStudentAdmin.html",msg="no data found",email=stem)
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/student_course",methods=['GET','POST'])
def student_course():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="accountant":
            if request.method=="POST":
                stem=request.form["H1"]
                sql="select * from course_master"
                cur=create_connection()
                cur.execute(sql)
                data=cur.fetchall()
                return render_template("StudentCourse.html",courses=data,email=stem)
            else:
                return render_template("StudentCourse.html",msg="Select The student")

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))

@myapp.route("/student_course1",methods=['GET','POST'])
def student_course1():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="accountant":
            if request.method=="POST":
                stem=request.form["H1"]
                course=request.form["H2"]
                fee=request.form["H3"]
                duration=request.form["H4"]
                remarks=request.form["T1"]
                dt=date.today()
                cur=create_connection()
                sql="insert into student_course values(0,'"+stem+"','"+course+"','"+fee+"','"+str(duration)+"','"+str(dt)+"','"+remarks+"')"
                cur.execute(sql)
                n1=cur.rowcount
                if n1==1:
                    return render_template("StudentCourse1.html",msg="Data Saved Successfully",email=stem)
                else:
                    return render_template("StudentCourse1.html",msg="No Data Saved",email=stem)
            else:
                return render_template("StudentCourse1.html",msg="Select The student")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))





@myapp.route("/student_course_admin",methods=['GET','POST'])
def student_course_admin():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="admin":
            if request.method=="POST":
                stem=request.form["H1"]
                sql="select * from course_master"
                cur=create_connection()
                cur.execute(sql)
                data=cur.fetchall()
                return render_template("StudentCourseAdmin.html",courses=data,email=stem)
            else:
                return render_template("StudentCourseAdmin.html",msg="Select The student")

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))

@myapp.route("/student_course_admin1",methods=['GET','POST'])
def student_course_admin1():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="admin":
            if request.method=="POST":
                stem=request.form["H1"]
                course=request.form["H2"]
                fee=request.form["H3"]
                duration=request.form["H4"]
                remarks=request.form["T1"]
                dt=date.today()
                cur=create_connection()
                sql="insert into student_course values(0,'"+stem+"','"+course+"','"+fee+"','"+str(duration)+"','"+str(dt)+"','"+remarks+"')"
                cur.execute(sql)
                n1=cur.rowcount
                if n1==1:
                    return render_template("StudentCourseAdmin1.html",msg="Data Saved Successfully",email=stem)
                else:
                    return render_template("StudentCourseAdmin1.html",msg="No Data Saved",email=stem)
            else:
                return render_template("StudentCourseAdmin1.html",msg="Select The student")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))







@myapp.route("/fee_deposit",methods=['GET','POST'])
def fee_deposit():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant":
          if request.method == "POST":
                stem = request.form["H1"]
                course=request.form["H2"]
                cid=request.form["H3"]
                return render_template("FeeDeposit.html", course=course,email=stem,cid=cid)
          else:
                return render_template("FeeDeposit.html", msg="Select the Course")

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/fee_deposit1",methods=['GET','POST'])
def fee_deposit1():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="accountant":
            if request.method=="POST":
                stem=request.form["T1"]
                course=request.form["T2"]

                amount=request.form["T3"]
                paymentmethod=request.form["T4"]
                remarks=request.form["T5"]
                cid=request.form["cid"]
                dt=date.today()
                cur=create_connection()
                sql="insert into fee_trans values(0,'"+stem+"','"+course+"','"+cid+"','"+amount+"','"+paymentmethod+"','"+str(dt)+"','"+remarks+"')"
                cur.execute(sql)
                n1=cur.rowcount
                if n1==1:
                    return render_template("FeeDeposit1.html",msg="Data Saved Successfully",email=stem)
                else:
                    return render_template("FeeDeposit1.html",msg="No Data Saved",email=stem)
            else:
                return render_template("FeeDeposit1.html",msg="Select The Course")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/fee_deposit_admin",methods=['GET','POST'])
def fee_deposit_admin():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
          if request.method == "POST":
                stem = request.form["H1"]
                course=request.form["H2"]
                cid=request.form["H3"]
                return render_template("FeeDepositAdmin.html", course=course,email=stem,cid=cid)
          else:
                return render_template("FeeDepositAdmin.html", msg="Select the Course")

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))




@myapp.route("/fee_deposit_admin1",methods=['GET','POST'])
def fee_deposit_admin1():
    if "usertype" in session:
        ut=session["usertype"]

        if ut =="admin":
            if request.method=="POST":
                stem=request.form["T1"]
                course=request.form["T2"]

                amount=request.form["T3"]
                paymentmethod=request.form["T4"]
                remarks=request.form["T5"]
                cid=request.form["cid"]
                dt=date.today()
                cur=create_connection()
                sql="insert into fee_trans values(0,'"+stem+"','"+course+"','"+cid+"','"+amount+"','"+paymentmethod+"','"+str(dt)+"','"+remarks+"')"
                cur.execute(sql)
                n1=cur.rowcount
                if n1==1:
                    return render_template("FeeDepositAdmin1.html",msg="Data Saved Successfully",email=stem)
                else:
                    return render_template("FeeDepositAdmin1.html",msg="No Data Saved",email=stem)
            else:
                return render_template("FeeDepositAdmin1.html",msg="Select The Course")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))









@myapp.route("/edit_course", methods=['GET', 'POST'])
def edit_course():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "accountant":
            if request.method == "POST":
                cid = request.form["H2"]
                sql = "select * from student_course where st_ccourse_id='" + cid + "'"

                cur = create_connection()
                cur.execute(sql)
                n = cur.rowcount

                if (n == 1):
                    data = cur.fetchone()
                    return render_template("EditCourse.html", record=data)
                else:
                    return render_template("EditCourse.html", msg="no data found")

            else:
                return redirect(url_for("view_student"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))

@myapp.route("/edit_course1", methods=['GET', 'POST'])
def edit_course1():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "accountant":
            if request.method == "POST":
                cid=request.form["cid"]
                StudentId = request.form["T1"]
                Course = request.form["T2"]
                Fee = request.form["T3"]
                Duration = request.form["T4"]
                JoiningDate = request.form["T5"]
                Remarks = request.form["T6"]

                cur = create_connection()
                s1 = "update student_course set course='" + Course + "',fee='" + Fee + "',duration='"+Duration+"',joining_date='" + JoiningDate + "',remark='"+Remarks+"'  where st_ccourse_id='" + cid + "' "

                cur.execute(s1)
                n1 = cur.rowcount
                if (n1 == 1):
                    return render_template("EditCourse1.html", msg="Data Changes are Saved Successfully",email=StudentId)
                else:
                    return render_template("EditCourse1.html", msg="No Data Saved",email=StudentId)
            else:
                return redirect(url_for("view_student"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))







@myapp.route("/edit_course_admin", methods=['GET', 'POST'])
def edit_course_admin():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "admin":
            if request.method == "POST":
                cid = request.form["H2"]
                sql = "select * from student_course where st_ccourse_id='" + cid + "'"

                cur = create_connection()
                cur.execute(sql)
                n = cur.rowcount

                if (n == 1):
                    data = cur.fetchone()
                    return render_template("EditCourseAdmin.html", record=data)
                else:
                    return render_template("EditCourseAdmin.html", msg="no data found")

            else:
                return redirect(url_for("view_student_admin"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))

@myapp.route("/edit_course_admin1", methods=['GET', 'POST'])
def edit_course_admin1():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "admin":
            if request.method == "POST":
                cid=request.form["cid"]
                StudentId = request.form["T1"]
                Course = request.form["T2"]
                Fee = request.form["T3"]
                Duration = request.form["T4"]
                JoiningDate = request.form["T5"]
                Remarks = request.form["T6"]

                cur = create_connection()
                s1 = "update student_course set course='" + Course + "',fee='" + Fee + "',duration='"+Duration+"',joining_date='" + JoiningDate + "',remark='"+Remarks+"'  where st_ccourse_id='" + cid + "' "

                cur.execute(s1)
                n1 = cur.rowcount
                if (n1 == 1):
                    return render_template("EditCourseAdmin1.html", msg="Data Changes are Saved Successfully",email=StudentId)
                else:
                    return render_template("EditCourseAdmin1.html", msg="No Data Saved",email=StudentId)
            else:
                return redirect(url_for("view_student_admin"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))











@myapp.route("/delete_course",methods=['GET','POST'])
def delete_course():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant":
            if request.method=="POST":
                cid = request.form["H2"]

                sql="select * from student_course where st_ccourse_id='"+cid+"'"
                print(sql)
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                print(n)
                if (n==1):
                    data=cur.fetchone()
                    return render_template("DeleteCourse.html",record=data)
                else:
                    return render_template("DeleteCourse.html",msg="No Data Found")
            else:
                return redirect(url_for("view_student"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_course1",methods=['GET','POST'])
def delete_course1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="accountant":
            if request.method=="POST":
                cid=request.form["cid"]
                em=request.form["H_email"]
                cur=create_connection()
                s1="delete from student_course where st_ccourse_id='"+cid+"'"

                cur.execute(s1)
                n1=cur.rowcount



                if n1==1:
                    return render_template("DeleteCourse1.html",msg="Data Deleted Successfully",email=em)
                else:
                    return render_template("DeleteCourse1.html",msg="Data not Deleted",email=em)
            else:
                return redirect(url_for("view_student"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))






@myapp.route("/delete_course_admin",methods=['GET','POST'])
def delete_course_admin():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                cid = request.form["H2"]

                sql="select * from student_course where st_ccourse_id='"+cid+"'"
                print(sql)
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                print(n)
                if (n==1):
                    data=cur.fetchone()
                    return render_template("DeleteCourseAdmin.html",record=data)
                else:
                    return render_template("DeleteCourseAdmin.html",msg="No Data Found")
            else:
                return redirect(url_for("view_student_admin"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_course_admin1",methods=['GET','POST'])
def delete_course_admin1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                cid=request.form["cid"]
                em=request.form["H_email"]
                cur=create_connection()
                s1="delete from student_course where st_ccourse_id='"+cid+"'"

                cur.execute(s1)
                n1=cur.rowcount



                if n1==1:
                    return render_template("DeleteCourseAdmin1.html",msg="Data Deleted Successfully",email=em)
                else:
                    return render_template("DeleteCourseAdmin1.html",msg="Data not Deleted",email=em)
            else:
                return redirect(url_for("view_student_admin"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))








@myapp.route("/edit_trans", methods=['GET', 'POST'])
def edit_trans():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "admin":
            if request.method == "POST":
                tno=request.form["tno"]
                email=request.form["H1"]
                course=request.form["H2"]

                sql = "select * from fee_trans where tno='" + tno + "'"
                print(sql)
                cur = create_connection()
                cur.execute(sql)
                n = cur.rowcount
                print(n)
                if (n == 1):
                    data = cur.fetchone()
                    return render_template("EditTrans.html", record=data,email=email)
                else:
                    return render_template("EditTrans.html", msg="no data found")

            else:
                return redirect(url_for("view_student_admin"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))

@myapp.route("/edit_trans1", methods=['GET', 'POST'])
def edit_trans1():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "admin":
            if request.method == "POST":
                tno=request.form["tno"]
                email=request.form["H1"]
                amt = request.form["T4"]
                pay_method = request.form["T5"]
                dep_date = request.form["T6"]

                Remarks = request.form["T7"]

                cur = create_connection()
                s1 = "update fee_trans set amt='" + amt + "',pay_method='"+pay_method+"',dep_date='" + dep_date + "',remark='"+Remarks+"'  where tno='"+tno+"' "

                cur.execute(s1)
                n1 = cur.rowcount
                if (n1 == 1):
                    return render_template("EditTrans1.html", msg="Data Changes are Saved Successfully",tno=tno,email=email)
                else:
                    return render_template("EditCourse1.html", msg="No Data Saved",tno=tno,email=email)
            else:
                return redirect(url_for("view_student_admin"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))



@myapp.route("/delete_trans",methods=['GET','POST'])
def delete_trans():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "admin":
            if request.method == "POST":
                tno=request.form["tno"]
                em=request.form["email"]

                sql = "select * from fee_trans where tno="+str(tno)
                print(sql)
                cur = create_connection()
                cur.execute(sql)
                n=cur.rowcount
                print(n)
                if (n == 1):
                    data=cur.fetchone()
                    return render_template("DeleteTrans.html",record=data,email=em)
                else:
                    return render_template("DeleteTrans.html",msg="No Data Found",email=em)
            else:
                return redirect(url_for("view_student_admin"))

        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/delete_trans1",methods=['GET','POST'])
def delete_trans1():
    if "usertype" in session:
        ut = session["usertype"]
        if ut == "admin":
            if request.method == "POST":
                tno=request.form["tno"]
                email=request.form["email"]

                sql="delete from fee_trans where tno='"+tno+"'"
                cur = create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n == 1):
                    return render_template("DeleteTrans1.html",msg="Data Deleted Successfully",email=email)
                else:
                    return render_template("DeleteTrans1.html",msg="Data not Deleted",email=email)

            else:
                return redirect(url_for("view_student_admin"))
        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))


@myapp.route("/student_grievance",methods=['GET','POST'])
def student_grievance():
    if "usertype" in session:
        ut=session["usertype"]
        stem=session["email"]
        if ut == "student":
            if request.method == "POST":


                Gsubject=request.form["T1"]
                Gmessege=request.form["T2"]
                Gdate=date.today()

                cur=create_connection()

                sql="insert into grievance_data values (0,'"+stem+"','"+Gsubject+"','"+Gmessege+"','"+str(Gdate)+"')"

                cur.execute(sql)
                n=cur.rowcount
                if (n == 1):
                    return render_template("StudentGrievance.html",msg="Sent Successfully",email=stem)
                else:
                    return render_template("StudentGrievance.html",msg="Sending Unsuccessful",email=stem)
            else:
                return render_template("StudentGrievance.html")
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))



@myapp.route("/show_grievance",methods=['GET','POST'])
def show_grievance():
    if "usertype" in session:
        ut=session["usertype"]

        if ut == "admin":


            sql="select * from grievance_data"
            cur = create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowGrievance.html",record=data)
            else:
                return render_template("ShowGrievance.html",msg="No Data Found")
        else:
            return render_template("auth_error")
    else:
        return redirect(url_for("auth_error"))





@myapp.route("/reply_grievance",methods=['GET','POST'])
def reply_grievance():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":
                gid=request.form["H1"]
                sql="select * from grievance_data where gid='"+gid+"'"
                cur=create_connection()
                cur.execute(sql)
                n=cur.rowcount
                if (n==1):
                    data=cur.fetchone()
                    return render_template("ReplyGrievance.html",record=data)
                else:
                    return render_template("ReplyGrievance.html",msg="no data found")

            else:
                return redirect(url_for("show_grievance"))
        else:
            return redirect(url_for("auth_error"))
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/reply_grievance1",methods=['GET','POST'])
def reply_grievance1():
    if "usertype" in session:
        ut=session["usertype"]
        if ut =="admin":
            if request.method=="POST":

                gid = request.form["gid"]
                solution = request.form["T3"]
                solutiondate = date.today()
                solby=session["email"]

                cur=create_connection()
                s1="insert into solutions values(0,'"+gid+"','"+solution+"','"+str(solutiondate)+"','"+solby+"')"

                cur.execute(s1)
                n1=cur.rowcount
                if (n1==1):
                    return render_template("ReplyGrievance1.html",msg="Msg sent Successfully")
                else:
                    return render_template("ReplyGrievance1.html",msg="No Data Saved")
            else:
                return redirect(url_for("show_grievance"))

        else:
            return redirect(url_for("auth_error"))

    else:
        return redirect(url_for("auth_error"))



@myapp.route("/show_solution",methods=['GET','POST'])
def show_solution():
    if "usertype" in session:
        ut=session["usertype"]

        if ut == "admin":

            gid=request.form["gid"]
            sql="select * from solutions where gid='"+gid+"'"

            cur = create_connection()
            cur.execute(sql)
            n=cur.rowcount
            if (n>0):
                data=cur.fetchall()
                return render_template("ShowSolution.html",record=data)
            else:
                return render_template("ShowSolution.html",msg="No Data Found")
        else:
            return render_template("auth_error")
    else:
        return redirect(url_for("auth_error"))


@myapp.route("/my_grievance", methods=['GET', 'POST'])
def my_grievance():
    if "usertype" in session:
        ut = session["usertype"]

        if ut == "student":

            stem=session["email"]
            sql = "select * from grievance_data__solutions where sid='"+stem+"'"

            cur = create_connection()
            cur.execute(sql)
            n = cur.rowcount
            if (n>0):
                data=cur.fetchall()
                sql1="select * from grievance_data where sid='"+stem+"'"
                cur=create_connection()
                cur.execute(sql1)
                grievance=cur.fetchall()

                return render_template("MyGrievance.html", record=data,grievance=grievance)
            else:
                    return render_template("MyGrievance.html", msg="no data found")

        else:
            return render_template("auth_error")
    else:
        return redirect(url_for("auth_error"))







if __name__ == "__main__":
    myapp.run(debug=True)

