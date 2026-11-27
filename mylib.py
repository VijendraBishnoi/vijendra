import pymysql
def create_connection():
    conn = pymysql.connect(host='localhost',
                           port=3306,
                           user='root',
                           password='12345678',
                           db='studentaccounts',
                           autocommit=True,)
    cur=conn.cursor()
    return cur

def getadmin(email):
    cur=create_connection()
    sql="select * from admindata where email='%s'"%(email)
    cur.execute(sql)
    data=cur.fetchone()
    return data

def getaccountant(email):
    cur=create_connection()
    sql="select * from accountantdata where email='%s'"%(email)
    cur.execute(sql)
    data=cur.fetchone()
    return data

def get_paid_fee(st_course_id,st_id):
    cur=create_connection()
    sql="select * from fee_trans where st_course_id='%s' and st_id='%s'"%(str(st_course_id),st_id)
    cur.execute(sql)
    n=cur.rowcount

    s=0
    if n>0:
        data=cur.fetchall()
        for d in data:
            s+=int(d[4])
    return s

