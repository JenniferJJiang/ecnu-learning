# daily-edu-news 安装（精简版）

## 方式一：本地模式（推荐，零凭证零配置）
适用：任何支持"技能目录"的 Agent，不想申请云凭证时。
1. 把 `daily-edu-news/` 整个目录放进你的 Agent 技能目录。
2. 打开 SKILL.md，只改三处：`<KB_主>`、`<KB_科研>` 改成你的本地目录名（如 `kb_main`/`kb_research`），`<目标地区>` 改成城市（如 `上海`）。
3. 说「更新今日资讯」，结果直接落在本地目录，完事。

## 方式二：ima.copilot 模式
适用：想直接写入 ima 知识库。
1. 在 ima 建两个知识库，记住名字（不用记 ID）。
2. 打开 SKILL.md，把 `<KB_主>`/`<KB_科研>` 填成这两个名字，`<目标地区>` 填城市。
3. 凭证二选一：
   - 简单：在 SKILL.md 顶部「配置」区填 `client_id` / `api_key`
   - 或：`export IMA_OPENAPI_CLIENTID=... && export IMA_OPENAPI_APIKEY=...`
4. 注册：`ima_skill_create -d <daily-edu-news目录路径>`
5. 说「更新今日资讯」验证，文件夹自动建。
