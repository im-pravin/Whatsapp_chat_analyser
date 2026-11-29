from urlextract import URLExtract
import pandas as pd
from collections import Counter
import streamlit as st
from wordcloud import WordCloud
import emoji



extract = URLExtract()

def fetch_stats(selected_user,df):

    # Chat age is based on the first message in the full export, regardless
    # of which user is selected for the other statistics.
    chat_dates = df['date'].dropna()
    total_days = (pd.Timestamp.now().date() - chat_dates.min().date()).days if not chat_dates.empty else 0

    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    # fetch the number of messages
    num_messages = df.shape[0]

    # fetch the total number of words
    words = []
    for message in df['message']:
        words.extend(message.split())

    # fetch number of media messages
    num_media_messages = df[df['message'] == '<Media omitted>\n'].shape[0]

    # fetch number of links shared
    links = []
    for message in df['message']:
        links.extend(extract.find_urls(message))

    return num_messages,len(words),num_media_messages,len(links),total_days

def most_busy_person(df):
    x = df['user'].value_counts().head()
    df_new = round((df['user'].value_counts()/df.shape[0])*100, 2).reset_index().rename(columns={'index': 'name', 'user': 'percent'})
    return x, df_new

def create_wordcloud(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
        
    with open('stop_hinglish.txt', 'r') as f:
        stop_words = set(f.read().lower().split())
        
    temp = df[df["user"] != "group_notification"]
    temp = temp[temp["message"] != "<Media omitted>\n"]
    
    def remove_stop_words(message):
        y = []
        for word in message.lower().split():
            if word not in stop_words:
                y.append(word)
        return " ".join(y)
        
    wc = WordCloud(width=500, height=500, min_font_size=10, background_color='white')
    temp['message'] = temp['message'].apply(remove_stop_words)
    df_wc = wc.generate(temp['message'].str.cat(sep=" "))
    return df_wc

def most_frequent_words(selected_user, df):
    
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]
    
    temp = df[df["user"] != "group_notification"]
    temp = temp[temp["message"] != "<Media omitted>\n"]
    
    with open('stop_hinglish.txt', 'r') as f:
        stop_words = set(f.read().lower().split())
    
    words = []
    for message in temp["message"]:
        for word in message.lower().split():
            if word not in stop_words:
                words.append(word)
                
    
    most_commno = pd.DataFrame(Counter(words).most_common(10))
    return most_commno

def count_emojis(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    emojis = []
    for message in df['message']:
        if isinstance(message, str):
            emojis.extend(item['emoji'] for item in emoji.emoji_list(message))
    
    return pd.DataFrame(Counter(emojis).most_common(10), columns=['emoji', 'count'])

def chat_activity_stats(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    chat = df[df['user'] != 'group_notification']
    weekdays = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
    hours = [pd.Timestamp(2000, 1, 1, hour).strftime('%I %p').lstrip('0') for hour in range(24)]

    activity = {
        'Year': chat['year'].value_counts().sort_index(),
        'Month': chat.groupby(['month_num', 'month']).size().sort_index().droplevel(0),
        'Weekday': chat['day_name'].value_counts().reindex(weekdays, fill_value=0),
        'Hour': chat['hour'].value_counts().reindex(range(24), fill_value=0).rename(index=dict(enumerate(hours)))
    }
    busiest = pd.DataFrame([
        {'period': period, 'busiest': counts.idxmax() if not counts.empty and counts.sum() else 'No messages',
         'messages': int(counts.max()) if not counts.empty else 0}
        for period, counts in activity.items()
    ])

    return activity, busiest
 
            
def timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    timeline = df.groupby(['year', 'month_num', 'month']).count()['message'].reset_index()
    
    time = []
    for i in range(timeline.shape[0]):
        time.append(timeline['month'][i] + "-" + str(timeline['year'][i]))

    timeline['time'] = time
    return timeline

def daily_timeline(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]

    daily_timeline = df.groupby('only_date').count()['message'].reset_index()
    
    return daily_timeline

def week_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]    
    
    return df['day_name'].value_counts()

def month_activity_map(selected_user, df):
    if selected_user != 'Overall':
        df = df[df['user'] == selected_user]    
    
    return df['month'].value_counts()
