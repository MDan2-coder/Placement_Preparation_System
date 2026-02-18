import random
import pandas as pd
import matplotlib.pyplot as plt

def evaluate_quiz(user_answers, correct_answers, topics):
    score = sum(ua == ca for ua, ca in zip(user_answers, correct_answers))
    total = len(correct_answers)
    topic_perf = {}

    for topic, ua, ca in zip(topics, user_answers, correct_answers):
        if topic not in topic_perf:
            topic_perf[topic] = {"correct": 0, "total": 0}
        topic_perf[topic]["total"] += 1
        if ua == ca:
            topic_perf[topic]["correct"] += 1

    harder_topics = {t: 1 - v["correct"] / v["total"] for t, v in topic_perf.items()}

    return score, total, harder_topics

# def show_pie_chart(harder_topics):
#     labels = harder_topics.keys()
#     sizes = harder_topics.values()
#     plt.pie(sizes, labels=labels, autopct='%1.1f%%', startangle=90)
#     plt.title('Harder Topics (higher % = more mistakes)')
#     plt.axis('equal')
#     plt.show()
