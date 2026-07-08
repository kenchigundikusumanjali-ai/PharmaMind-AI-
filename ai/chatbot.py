def chatbot_reply(question):
    if 'stock' in question.lower():
        return 'You can review low-stock medicines from the inventory dashboard.'
    if 'report' in question.lower():
        return 'A monthly report can be generated from the analytics module.'
    return 'This is a starter AI assistant for PharmaMind AI.'
