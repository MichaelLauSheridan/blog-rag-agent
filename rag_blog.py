# RAG over real Blog API posts, using Gemini embeddings.
# Steps: load posts -> embed them -> find the closest ones -> let Gemini answer from them.
#
# Before running:
#   1. Start the Blog API (dotnet run, in the Blog.API folder)
#   2. Set GEMINI_API_KEY as an environment variable. Never put the key in this file.
#   3. pip install google-genai requests scikit-learn

import requests
from google import genai
from google.genai import types
from sklearn.metrics.pairwise import cosine_similarity

POSTS_URL = "http://localhost:5062/api/posts"
EMBEDDING_MODEL = "gemini-embedding-2"
ANSWER_MODEL = "gemini-3.5-flash-lite"

# How many posts to give Gemini at most
MAX_POSTS = 2

# Posts below this score count as unrelated. 0.55 comes from a small test:
# the France question scored about 0.50 to 0.52, the Azure match scored 0.60.
MINIMUM_SCORE = 0.55

# Finds GEMINI_API_KEY by itself
client = genai.Client()


def load_posts():
    response = requests.get(POSTS_URL)
    # Stop here with a clear error if the API sent back a 4xx or 5xx code
    response.raise_for_status()
    return response.json()


def embed_texts(texts):
    # Wrap each text in its own Content. With this model, a plain list of
    # strings gets merged into ONE embedding instead of one per text.
    contents = []
    for text in texts:
        part = types.Part.from_text(text=text)
        contents.append(types.Content(parts=[part]))

    result = client.models.embed_content(model=EMBEDDING_MODEL, contents=contents)

    vectors = []
    for embedding in result.embeddings:
        vectors.append(embedding.values)
    return vectors


def get_score(match):
    return match["score"]


def find_closest_posts(question, posts):
    # Google's docs recommend these exact formats, so the model knows
    # which text is a document and which one is a search question.
    post_texts = []
    for post in posts:
        post_texts.append(f"title: {post['title']} | text: {post['content']}")
    question_text = f"task: question answering | query: {question}"

    post_vectors = embed_texts(post_texts)
    question_vectors = embed_texts([question_text])

    # [0] because we only asked one question
    scores = cosine_similarity(question_vectors, post_vectors)[0]

    # Keep each post together with its score, so sorting doesn't mix them up
    matches = []
    for i in range(len(posts)):
        matches.append({"post": posts[i], "score": scores[i]})

    # Highest score first. key tells sort which value to compare.
    matches.sort(key=get_score, reverse=True)

    print("Scores:")
    for match in matches:
        print(f"  {match['score']:.2f}  {match['post']['title']}")

    # Look at the top posts only, and drop any that score too low
    closest_posts = []
    for match in matches[:MAX_POSTS]:
        if match["score"] >= MINIMUM_SCORE:
            closest_posts.append(match["post"])
    return closest_posts


def answer_question(question, closest_posts):
    posts_text = ""
    for post in closest_posts:
        posts_text += f"Blog post: {post['title']}\n{post['content']}\n\n"

    prompt = (
        "Answer the question using only the blog posts below.\n"
        "If the posts don't have the answer, say you don't know.\n\n"
        f"{posts_text}"
        f"Question: {question}"
    )
    interaction = client.interactions.create(model=ANSWER_MODEL, input=prompt)
    return interaction.output_text


posts = load_posts()

if len(posts) == 0:
    print("Your blog has no posts yet. Run add_sample_posts.py first.")
else:
    question = input("Ask your blog a question: ")
    closest_posts = find_closest_posts(question, posts)

    if len(closest_posts) == 0:
        # Skip Gemini completely: there's nothing useful to send it
        print("\nNone of your posts are close enough to answer that.")
    else:
        print("\nUsing posts:")
        for post in closest_posts:
            print(f"  {post['title']}")
        print("\nAnswer:")
        print(answer_question(question, closest_posts))
