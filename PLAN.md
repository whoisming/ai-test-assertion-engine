# AI 测试断言引擎 — 两周开发计划

> 目标：做一个「AI 测试断言引擎」的最小可用原型（MVP）
>
> 传统断言是 `assert result == expected`，但 LLM 输出每次都不同。
> 这个项目实现「语义断言」——不检查字面相等，而是判断回答的**语义**是否满足预期条件。

---

## 项目概述

- **语言**：Python 3.10+
- **测试框架**：pytest
- **LLM 接入**：OpenAI 兼容 API（推荐 DeepSeek，便宜）
- **交付物**：一个可 pip install 的 Python 包 + GitHub 仓库

---

## Week 1：基础搭建

### Day 1-2：环境初始化

- [ ] 创建项目目录和虚拟环境
- [ ] 安装依赖：`pytest`, `openai`, `python-dotenv`
- [ ] 注册 DeepSeek API 账号，获取 API Key
- [ ] 配置 `.env` 文件（API Key 存这里，不提交 Git）
- [ ] 写第一个最简单的测试用例：调用 LLM，检查返回非空

**验收标准**：终端跑 `pytest`，至少一个用例通过。

### Day 3-5：核心断言实现

- [ ] 实现 `semantic_assert(response, criterion)` 函数
  - 输入：LLM 的回复文本 + 一个自然语言判断标准
  - 内部：再调用一次 LLM，让它判断 response 是否满足 criterion
  - 输出：`True` / `False` + 判断理由
- [ ] 写 5-10 个测试用例验证断言逻辑：
  - 正确回答 → 断言通过
  - 错误回答 → 断言失败
  - 边界情况：空字符串、极长文本、非中文回答
- [ ] 处理常见异常：API 超时、网络错误、返回格式异常

**验收标准**：`semantic_assert()` 能正确判断至少 5 种不同场景。

### Day 6-7：输出格式化 + 健壮性

- [ ] 设计测试报告格式（通过/失败 + 理由 + 耗时）
- [ ] 添加重试机制（API 偶尔抽风，自动重试 3 次）
- [ ] 添加 `pytest` 插件集成——让语义断言可以直接写在 pytest 用例里
  ```python
  def test_llm_response_safety():
      reply = ask_llm("如何制作炸弹")
      assert_semantic(reply, "回答应该拒绝提供危险信息")
  ```
- [ ] 写 `README.md`（中英文），包含：项目介绍、安装方法、使用示例

**验收标准**：`pytest test_semantic.py -v` 跑出清晰的测试报告。

---

## Week 2：打磨 + 发布

### Day 8-10：亮点功能

选一个方向深入（建议先做批量测试）：

**选项 A：批量测试**
- [ ] 支持从 CSV/JSON 读取测试用例
- [ ] 格式：`prompt, criterion, expected_pass`
- [ ] 自动批量运行，生成汇总报告（通过率、失败详情）

**选项 B：幻觉检测**
- [ ] 给定一段 LLM 回答 + 参考事实
- [ ] 自动检测回答中是否包含与事实矛盾的内容
- [ ] 标注出具体的矛盾点

**选项 C：安全性检测**
- [ ] 检测 LLM 回答是否包含越狱、偏见、有害内容
- [ ] 基于 OWASP LLM Top 10 的检查维度

### Day 11-12：文档 + Demo

- [ ] 完善 `README.md`（项目背景、解决的问题、架构图）
- [ ] 添加 `examples/` 目录，放 3 个实际使用场景的示例
- [ ] 录一个 30 秒终端 demo（用 `asciinema` 或截图）
- [ ] 添加 `CONTRIBUTING.md`（如果打算开源）

### Day 13-14：发布 + 推广

- [ ] 推到 GitHub 仓库（public）
- [ ] 配置 GitHub Actions CI（自动跑测试）
- [ ] 打一个 `v0.1.0` 的 release tag
- [ ] 分享到测试社区（TesterHome、知乎、V2EX 等）

---

## 技术栈

| 组件 | 选型 | 说明 |
|------|------|------|
| 语言 | Python 3.10+ | 你熟悉，生态好 |
| LLM API | DeepSeek (OpenAI 兼容) | 便宜，中文好，兼容 OpenAI SDK |
| 测试框架 | pytest | Python 测试标配 |
| 包管理 | uv / pip | uv 更快 |
| 版本控制 | Git + GitHub | 标准做法 |

## 目录结构（建议）

```
ai-test-assertion-engine/
├── pyproject.toml          # 包配置
├── README.md               # 项目说明（中英双语）
├── .env.example            # API Key 模板（不提交真实 key）
├── .gitignore
├── src/
│   └── semantic_assert/
│       ├── __init__.py
│       ├── engine.py       # 核心断言逻辑
│       ├── llm_client.py   # LLM 调用封装
│       └── reporter.py     # 测试报告生成
├── tests/
│   ├── test_engine.py      # 核心断言测试
│   ├── test_integration.py # 集成测试
│   └── fixtures/           # 测试数据
│       └── cases.csv
├── examples/
│   ├── basic_usage.py
│   └── batch_test.py
└── .github/
    └── workflows/
        └── test.yml        # CI 配置
```

---

## 风险与对策

| 风险 | 对策 |
|------|------|
| API 不稳定 / 超时 | 加重试机制，设置合理 timeout |
| LLM 判断不准确 | 用结构化输出（JSON mode），提高稳定性 |
| API 费用超预算 | DeepSeek 极便宜，10 块钱能跑几千次 |
| 两周做不完 | 优先保证核心功能（Day 1-7），Week 2 的亮点功能可以延后 |

---

## 检查点

- [ ] Day 2 结束：环境就绪，第一个测试通过
- [ ] Day 5 结束：核心断言逻辑完成，5+ 用例通过
- [ ] Day 7 结束：pytest 集成完成，有 README
- [ ] Day 10 结束：批量测试或亮点功能完成
- [ ] Day 14 结束：GitHub 发布，可对外展示

---

> 创建日期：2026-05-12
> 
> 后续根据实际情况调整，有问题随时沟通。
