# My Shared AI Memory (Private)

这是个人私有、跨设备、跨 AI Agent 共享的长期记忆工作区（基于 [Shared AI Memory](https://github.com/CodyQin/shared-ai-memory) 中立架构）。

> ⚠️ 本仓库仅限个人使用，必须始终保持 **Private**。严禁写入密码、Token、API Key、验证码、私钥、Cookie、身份证件、银行税务或未经确认的敏感隐私。

## 文件结构

| 文件/目录 | 用途 |
|---|---|
| `USER.md` | 稳定、低敏感的个人偏好、称呼与沟通方式 |
| `MEMORY.md` | 长期记忆精简索引（不堆积原始聊天记录） |
| `PROJECTS.md` | 当前项目状态、关键决定、阻塞与下一步 |
| `memory/inbox/<device-id>/` | 各设备独立的候选记忆收件箱（降低多设备冲突） |
| `memory/topics/` | 经确认后整理归档的主题长期记忆 |
| `skills/shared-memory/SKILL.md` | Agent 同步、冲突处理与隐私安全规则 |
| `AGENTS.md` / `CLAUDE.md` | 不同 Agent 的薄适配入口（指向同一份事实来源） |

## 日常口令

- **开始工作**：先拉取远端更新，再概括核心背景与当前项目。
- **记住这件事：……**：先生成候选记忆，经确认后写入当前设备 inbox。
- **同步我的记忆**：检查隐私与 Private 状态，拉取合并后提交推送并验证。
- **结束工作**：总结决定、进度与下一步，确认候选记忆后同步。
- **检查记忆系统**：只读自检认证、远端、Private 可见性、冲突与敏感信息。
