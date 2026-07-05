import psycopg2
from datetime import datetime, timedelta

valtoput=0

def Push(node):
    global valtoput
    
    try:
        connection = psycopg2.connect(database="perftest",
                                    user="conuser",
                                    password="12345",
                                    host="10.4.4.183",
                                    port=3000+node)
        cursor = connection.cursor()
        start= datetime.now()
        cursor.execute(f"""INSERT INTO epictable (field1, foobars) VALUES ({valtoput}, '{datetime.now().strftime("%Y-%m-%d %H:%M:%S")}');""")
        delay= datetime.now()-start
        status= 'Successfully wrote data'

        connection.commit()
        valtoput+=1
        connection.close()

        # record = cursor.fetchone()
        # print("Data from Database:- ", record, '\n')
    except Exception as e:
        delay=0
        status= 'Failed write data'
        print(e)
    return f"""{status} -- Delay= {delay}"""



for i in range(10000):
    print('Node 1: ', Push(0))
    print('Node 2: ', Push(1))
    print('Node 3: ', Push(2))