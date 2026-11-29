import streamlit as st
import preprocessor,helper
import matplotlib.pyplot as plt

st.sidebar.title("Whatsapp Chat Analyzer")

uploaded_file = st.sidebar.file_uploader("Choose a file")
if uploaded_file is not None:
    bytes_data = uploaded_file.getvalue()
    data = bytes_data.decode("utf-8")
    df = preprocessor.preprocess(data)
    
    # st.dataframe(df, use_container_width=True)
  
    # fetch unique users
    user_list = df['user'].unique().tolist()
    user_list.remove('group_notification')
    user_list.sort()
    user_list.insert(0,"Overall")

    selected_user = st.sidebar.selectbox("Show analysis",user_list)

    if st.sidebar.button("Show Analysis"):

        # Stats Area
        num_messages, words, num_media_messages, num_links, total_days = helper.fetch_stats(selected_user,df)
        st.title("Top Statistics")
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.subheader("Total Messages", anchor=False)
            st.subheader(num_messages)
        with col2:
            st.subheader("Total Words")
            st.subheader(words)
        with col3:
            st.subheader("Media Shared")
            st.subheader(num_media_messages)
        with col4:
            st.subheader("Links Shared")
            st.subheader(num_links)
        with col5:
            st.subheader("Total Days", anchor=False)
            st.subheader(total_days)
            valid_chat_dates = df['date'].dropna()
            if not valid_chat_dates.empty:
                chat_start = valid_chat_dates.min()
                st.caption(f"Since {chat_start:%d %b %Y}")
                
        # #Monthly Timeline Timeline
        # st.write("")
        # st.write("")
        # st.subheader("Monthly Timeline")
        # timeline = helper.timeline(selected_user, df)
        # fig, ax = plt.subplots()
        # ax.plot(timeline['time'], timeline['message'], color='green')
        # plt.xticks(rotation='vertical')
        # st.pyplot(fig)
        
        # #Daily timeline
        # st.write("")
        # st.write("")
        # st.subheader("Daily Timeline")
        # daily_timeline = helper.daily_timeline(selected_user, df)
        # fig, ax = plt.subplots()
        # ax.plot(daily_timeline['only_date'], daily_timeline['message'], color='red')
        # plt.xticks(rotation='vertical')
        # st.pyplot(fig)
        
        #Activity map
        st.write("")
        st.write("")
        st.subheader("Activity Map")
        activity, busiest_periods = helper.chat_activity_stats(selected_user, df)
        for period, counts in activity.items():
            st.write(f"Messages by {period}")
            fig, ax = plt.subplots(figsize=(10, 4))
            ax.bar(counts.index.astype(str), counts.values, color='teal')
            ax.set_ylabel("Messages")
            ax.tick_params(axis='x', rotation=45)
            fig.tight_layout()
            st.pyplot(fig)
        
        st.write("Busiest Period in Each Category")
        st.dataframe(busiest_periods, use_container_width=True, hide_index=True)
        
        #finding the busyest user in a group(Group level)
        st.write("")
        st.write("")
        if selected_user == 'Overall':
            
            st.subheader("Most Busy Users")
            x, new_df = helper.most_busy_person(df)
            fig, ax = plt.subplots()
            
            col1, col2 = st.columns(2)
            with col1:
                ax.bar(x.index, x.values, color='red')
                st.pyplot(fig)
            with col2:
                st.dataframe(new_df)
        
        st.write("")
        st.write("")
        
        #WordCloud create
        st.subheader("Word Cloud")
        df_wc = helper.create_wordcloud(selected_user, df)
        if df_wc is None:
            st.info("No words available for the word cloud after filtering.")
        else:
            fig, ax = plt.subplots()
            ax.imshow(df_wc)
            ax.axis("off")
            st.pyplot(fig)
        
        #Most commnon words
        st.write("")
        st.write("")
        st.subheader("Most Used Words")
        most_common = helper.most_frequent_words(selected_user, df)
        
        col1, col2 = st.columns(2)
        fig, ax = plt.subplots()
        
        with col1:
            ax.bar(most_common[0], most_common[1])
            plt.xticks(rotation='vertical')
            st.pyplot(fig)
        
        with col2:
            st.dataframe(most_common)

        #Emoji analysis
        st.write("")
        st.write("")
        st.subheader("Most Used Emojis")
        
        most_common_emojis = helper.count_emojis(selected_user, df)
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.dataframe(most_common_emojis)
        
        with col2:
            fig, ax = plt.subplots()
            ax.pie(most_common_emojis['count'], labels=most_common_emojis['emoji'], autopct="%0.2f")
            st.pyplot(fig)

        
