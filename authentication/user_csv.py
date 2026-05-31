import pandas as pd
import pymysql
import pymysql.cursors

db = pymysql.connect(host='fiiniixCompany.mysql.pythonanywhere-services.com',
                        user = 'fiiniixCompany',
                        password = 'ayobami1234',
                        db = 'fiiniixCompany$fiiniixtech',
                        charset='utf8mb4',
                        cursorclass=pymysql.cursors.DictCursor
                        )
cursor = db.cursor()

query = "select *  from User"
cursor.execute(query)

myallData = cursor.fetchall()

all_user_name = []
all_tweets = []
for  text,user_name in myallData:
    all_user_name.append(user_name)
    all_tweets.append(text)

#we need to store this data to CSV
dic = {'user_name' : all_user_name , 'tweets':all_tweets}
df = pd.DataFrame (dic)
df_csv = df.to_csv('/home/fiiniixCompany/csv')