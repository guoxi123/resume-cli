# Resume CLI

一个基于 Python 的简历解析和 AI 匹配评分 CLI 工具。

## 功能特性

- **PDF 解析**: 读取本地 PDF 简历并提取文本内容
- **AI 信息提取**: 调用 AI 模型从简历中提取结构化信息（姓名、电话、邮箱、教育经历、技能等）
- **JD 匹配评分**: 输入简历和岗位描述，调用 AI 进行匹配评分

## 安装

```bash
# 克隆项目
git clone <repository-url>
cd resume-cli

# 安装依赖
pip install -e .

# 或者使用 Makefile
make install
```

## 环境配置

复制 `.env.example` 文件并设置你的 OpenAI API Key：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
OPENAI_API_KEY=your-api-key-here
```

## 使用方法

### 解析 PDF 简历

```bash
resume-cli parse ./resume.pdf
```

保存结果到文件：

```bash
resume-cli parse ./resume.pdf --output result.json
```

### 提取结构化信息

```bash
resume-cli extract ./resume.pdf
```

使用 mock 模式（不调用真实 AI）：

```bash
resume-cli extract ./resume.pdf --mock
```

保存结果到文件：

```bash
resume-cli extract ./resume.pdf --mock --output info.json
```

### JD 匹配评分

```bash
resume-cli score ./resume.pdf --jd ./jd.txt
```

使用 mock 模式：

```bash
resume-cli score ./resume.pdf --jd ./jd.txt --mock
```

保存结果到文件：

```bash
resume-cli score ./resume.pdf --jd ./jd.txt --mock --output score.json
```

### 查看帮助

```bash
resume-cli --help
resume-cli parse --help
resume-cli extract --help
resume-cli score --help
```

## 输出格式

### 信息提取输出

```json
{
  "name": "张三",
  "phone": "13800138000",
  "email": "zhangsan@example.com",
  "city": "北京",
  "education": [
    {
      "school": "北京大学",
      "major": "计算机科学与技术",
      "degree": "本科",
      "graduation_time": "2020-06"
    }
  ],
  "skills": ["Python", "Java", "JavaScript", "SQL"]
}
```

### 匹配评分输出

```json
{
  "overall_score": 82,
  "skill_score": 88,
  "experience_score": 80,
  "education_score": 75,
  "comment": "候选人具备较好的全栈开发基础，技能与岗位要求较匹配，但缺少明确的大模型应用经验。",
  "interview_questions": [
    "请介绍一个你主导过的全栈项目。",
    "你是否有调用大模型 API 的实际经验？"
  ]
}
```

## 项目结构

```
resume-cli/
├── src/
│   ├── resume_cli/
│   │   ├── __init__.py
│   │   ├── cli.py          # CLI 命令定义
│   │   ├── pdf_parser.py   # PDF 解析模块
│   │   ├── ai_extractor.py # AI 信息提取模块
│   │   ├── resume_matcher.py # JD 匹配评分模块
│   │   ├── llm/            # LLM 接口模块
│   │   │   └── llm.py
│   │   ├── prompts/        # 提示词模板
│   │   │   ├── extract.py
│   │   │   └── matcher.py
│   │   └── utils/          # 工具模块
│   │       ├── exceptions.py
│   │       └── logger.py
│   └── resume_cli.egg-info/ # 包元数据
├── tests/                  # 测试文件
├── logs/                   # 日志文件
├── .env                    # 环境变量
├── .env.example            # 环境变量示例
├── Makefile               # Makefile
├── pyproject.toml         # 项目配置
├── requirements.txt       # 依赖列表
├── README.md              # 项目说明
├── jd.txt                 # JD 示例文件
└── resume.pdf             # 简历示例文件
```

## 测试

运行测试：

```bash
make test
```

## Mock 模式

Mock 模式允许在没有 OpenAI API Key 的情况下演示功能。使用 `--mock` 参数启用：

```bash
resume-cli extract ./resume.pdf --mock
resume-cli score ./resume.pdf --jd ./jd.txt --mock
```

## 支持的异常处理

- 文件不存在
- 文件不是 PDF 格式
- PDF 无法读取
- PDF 文本内容为空
- JD 文件不存在或为空
- AI 调用失败
- AI 返回结果 JSON 格式错误