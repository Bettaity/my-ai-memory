# Shared AI Memory — Agent Entry

本目录是跨 AI Agent 共享的纯 Markdown 记忆工作区。

## 核心原则

1. **唯一事实来源**：所有记忆保存在普通 Markdown（`USER.md`、`MEMORY.md`、`PROJECTS.md`、`memory/topics/`、`memory/inbox/`）中，不维护各 Agent 专属的重复副本。
2. **遵循技能规则**：会话开始及执行日常口令（`开始工作`、`记住这件事`、`同步我的记忆`、`结束工作`、`检查记忆系统`、`帮我开启跨电脑云同步`）时，严格按 `skills/shared-memory/SKILL.md` 执行。
3. **即装即用、不打扰**：不要在首次加载时强行抛出问卷；日常边用边记，默认本机安全运行。

## 安全红线

- 严禁索取或记录密码、验证码、Token、API Key、私钥、Cookie、身份证件、银行税务或未经确认的敏感隐私。
- 严禁覆盖、删除已有文件或强行丢弃冲突中的任意一方内容。
- 严禁将个人记忆推送至任何 `PUBLIC` 仓库；开启云同步后，每次推送前必须验证目标仓库明确为 `PRIVATE`。
