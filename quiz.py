from flask import Flask, render_template_string, request
import random, re

app = Flask(__name__)

# --------- 载入题库函数保持不变 ---------
def load_questions(file_path):
    questions = []
    current_type = None
    lines = open(file_path, encoding="utf-8").read().splitlines()
    i = 0
    while i < len(lines):
        line = lines[i].strip()
        if "单项选择题" in line:
            current_type = "单选"
        elif "多项选择题" in line:
            current_type = "多选"
        q_match = re.match(r"\d+\.\s*(.+)", line)
        if q_match:
            full_text = q_match.group(1)
            ans_match = re.search(r"（\s*([A-Z]+)\s*）", full_text)
            if not ans_match:
                i += 1
                continue
            answer = set(ans_match.group(1))
            question_text = re.sub(r"（\s*[A-Z]+\s*）", "（ ）", full_text).strip()
            content_lines = []
            i += 1
            while i < len(lines):
                next_line = lines[i].strip()
                if re.match(r"\d+\.", next_line) or "选择题" in next_line:
                    break
                if next_line:
                    content_lines.append(next_line)
                i += 1
            questions.append({
                "type": current_type,
                "question": question_text,
                "content": content_lines,
                "answer": answer
            })
            continue
        i += 1
    return questions

bank = load_questions("question_bank.txt")

# --------- Web 页面模板 ---------
HTML = '''
<!doctype html>
<html>
<head>
  <title>刷题系统</title>
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body>
  <h2>刷题系统</h2>
  {% if question %}
    <form method="post">
      <p><b>题型：{{question.type}}</b></p>
      <p>{{question.question}}</p>
      {% for line in question.content %}
        <p>{{line}}</p>
      {% endfor %}
      <p>你的答案：<input name="answer" autofocus></p>
      <input type="hidden" name="qid" value="{{qid}}">
      <input type="submit" value="提交">
    </form>
    {% if result %}
      <p><b>{{result}}</b> 正确答案：{{correct}}</p>
    {% endif %}
  {% else %}
    <p>题库为空</p>
  {% endif %}
</body>
</html>
'''

# --------- 随机抽题逻辑 ---------
def normalize_answer(ans):
    return set(re.sub(r"[^A-Z]", "", ans.upper()))

@app.route("/", methods=["GET", "POST"])
def index():
    if not bank:
        return "题库为空"
    qid = random.randint(0, len(bank)-1)
    question = bank[qid]
    result = None
    correct = "".join(sorted(question["answer"]))
    if request.method == "POST":
        user_input = request.form.get("answer", "")
        user_answer = normalize_answer(user_input)
        if user_answer == question["answer"]:
            result = "√ 正确"
        else:
            result = "× 错误"
    return render_template_string(HTML, question=question, result=result, correct=correct, qid=qid)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
