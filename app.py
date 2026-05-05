from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

# 硅基流动配置
API_KEY = "sk-flzlsviqurmubibmgejytxlebjndjrvjqfcrnvndodimhqsx"
API_URL = "https://api.siliconflow.cn/v1/chat/completions"
MODEL = "Qwen/Qwen2.5-7B-Instruct"  # 免费额度多，速度快

# 如果你想用 Claude 模型，可以换成：
# MODEL = "anthropic/claude-3.5-sonnet"

@app.route('/polish', methods=['POST'])
def polish():
    data = request.json
    students = data.get('students', [])

    if not students:
        return jsonify({'error': '没有学生记录'}), 400

    # 构建提示词
    prompt = "请把以下托管学员的每日学习记录整理成一段连贯、专业的汇报文字。要求：\n1. 不偏离原意\n2. 语言流畅自然\n3. 适合汇报给机构\n4. 不要添加虚构内容\n\n学员记录：\n"

    for s in students:
        prompt += f"- {s['name']}：{s['content']}\n"

    prompt += "\n请直接输出整理后的汇报文字，不要添加额外解释。"

    # 调用硅基流动 API
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": MODEL,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": 1024,
        "temperature": 0.7
    }

    try:
        response = requests.post(API_URL, headers=headers, json=payload, timeout=60)
        result = response.json()

        if 'choices' in result and len(result['choices']) > 0:
            polished = result['choices'][0]['message']['content']
            return jsonify({'polished': polished})
        else:
            return jsonify({'error': 'API 返回错误', 'detail': result}), 500

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    print("服务启动中...")
    print("请在浏览器打开: http://localhost:5000")
    app.run(host='0.0.0.0', port=5000, debug=True)