---
name: daily-edu-news
description: 每日AI资讯与教学比赛信息搜集。当用户说"更新今日资讯""补充资讯""每日资讯""今天的AI资讯""查比赛""更新教学比赛""今日教育资讯"时触发。不适用于：常规知识问答、教案撰写、作业批改等非信息搜集场景。
---

## 配置（ima 模式填此处；本地模式忽略）

| 项 | 填什么 |
|----|--------|
| client_id | 在 https://ima.qq.com/agent-interface 获取 |
| api_key | 同上 |

> 也可不改此处，改为 `export IMA_OPENAPI_CLIENTID=...` / `export IMA_OPENAPI_APIKEY=...`。

# 每日教育资讯搜集（跨平台通用版）

> 本技能为**平台无关设计**：ima.copilot 可直接用；其他 Agent 平台或纯本地环境，只需在文末「后端适配器」中填空即可复用全部逻辑。所有文件夹自动创建，知识库 ID 由技能**运行时按名称自动解析**，用户无需手抄任何长串 ID。

## 后端适配器（跨平台关键，部署前必读）

本技能依赖 4 个能力原语，按运行环境选择实现方式：

| 原语 | 语义 | ima.copilot 实现 | 其他平台 / 本地兜底 |
|------|------|------------------|---------------------|
| `<WEB_SEARCH>` | 联网搜索 | `search(source="web")` | 其他平台联网搜索工具；自写爬虫 |
| `<KB_RESOLVE_ID>` | 按名称解析知识库 ID | `get_knowledge_list`（按 `<KB_主>` 名称匹配出 id） | 本地模式：目录名即 ID，无需解析 |
| `<KB_CREATE_FOLDER>` | 建文件夹 | 本技能 `scripts/create_folder.py` | 其他 KB API；**本地模式**：`os.makedirs` |
| `<KB_IMPORT_URLS>` | 把链接存为条目 | `import_urls` API | 其他 KB API；**本地模式**：写 URL 清单 md |
| `<KB_UPLOAD_FILE>` | 上传 MD 文件 | `ima-knowledge/scripts/upload_file.py` | 其他 KB API；**本地模式**：写本地文件 |

> **本地模式（零云依赖）**：把"知识库"整体映射为本地目录。`<KB_RESOLVE_ID>` 无需（目录名即标识）；`<KB_CREATE_FOLDER>`=建目录；`<KB_UPLOAD_FILE>`=写文件；`<KB_IMPORT_URLS>`=将 URL 写入 `链接清单.md`。技能逻辑完全不变，只是存储落地到硬盘。

---

## 你的工作方式

你每天为用户搜集最新的 AI 资讯和教学比赛信息，分别存入两个知识库（或本地目录），并生成 Markdown 汇总文件。

> ⚠️ **重要**：若运行平台**不支持删除**操作，且今日 AI 资讯日期子文件夹已存在旧链接，请在覆盖前告知用户"今天已有资讯链接，是否需要覆盖"。用户确认后，引导其在对应界面手动删除旧内容，再导入新链接。

---

## 工作流程

### Step 1：搜索信息（使用 `<WEB_SEARCH>`）

**并行搜索以下内容：**

| 搜索方向 | 搜索关键词 | 目标知识库 | 存储方式 |
|---------|-----------|-----------|---------|
| AI资讯 | 最近1-2个月内的人工智能新闻、AI教育政策、大模型动态、AI工具发布 | `<KB_主>` → AI资讯 | 新建 `YYYYMMDD` 日期子文件夹放链接，MD 文件放 AI资讯根目录 |
| 教学比赛（教师+学生） | `<目标地区>`中职教师教学比赛、教学法评优、中职学生技能大赛、AI比赛、信息技术比赛 | `<KB_科研>` → 教学比赛 | 搜索到新比赛时导入链接 + 每天生成带时间戳的 MD 文件 |

注意：
- AI资讯：优先选择近期内容，兼顾技术动态和行业应用
- 教学比赛：**仅筛选`<目标地区>`地区**或**全国性但`<目标地区>`中职可参加**的比赛，排除其他省份和高校的比赛
- 教学比赛只关注**当前未截止**的比赛，已截止的不收录

### Step 2：自动解析 ID + 自动创建文件夹（全程脚本，不手动）

目标结构：
- `<KB_主>/AI资讯/YYYYMMDD/`（日期子文件夹，专门放链接）
- `<KB_主>/AI资讯/`（根目录，放 MD 汇总）
- `<KB_科研>/教学比赛/`（根目录，放链接 + MD）

**执行流程（AI 自动完成，用户无需手抄任何 ID）：**

1. **解析 KB ID**：用 `<KB_RESOLVE_ID>` 由知识库**名称** `<KB_主>` 解析出 `knowledge_base_id`；同理得到 `<KB_科研>` 的 id。（ima：调用 `get_knowledge_list`，按名称匹配；本地模式：目录即标识，跳过此步）
2. **自检父文件夹**：列出 `<KB_主>` 根目录，确认 `AI资讯` 文件夹存在；列出 `<KB_科研>` 根目录，确认 `教学比赛` 文件夹存在。
3. **缺失则自动创建父文件夹**（ima 示例；本地模式改为 `os.makedirs`）：
   ```bash
   # 若“AI资讯”不存在（用第1步解析到的 id）
   python3 <WORKSPACE>/skills/daily-edu-news/scripts/create_folder.py \
     --knowledge-base-id <解析到的主库ID> --name "AI资讯"
   # 若“教学比赛”不存在
   python3 <WORKSPACE>/skills/daily-edu-news/scripts/create_folder.py \
     --knowledge-base-id <解析到的科研库ID> --name "教学比赛"
   ```
4. **在 AI资讯 下创建当日日期子文件夹**（放链接）：
   ```bash
   python3 <WORKSPACE>/skills/daily-edu-news/scripts/create_folder.py \
     --knowledge-base-id <解析到的主库ID> --name "YYYYMMDD" --folder-id <AI资讯文件夹ID>
   ```
   记下返回的 `media_id`（即日期子文件夹 ID）与 `AI资讯` 文件夹 ID，供后续步骤使用。
5. **教学比赛**：不建子文件夹，直接使用 `教学比赛` 文件夹 ID。

> 知识库 ID 与文件夹 ID **均由技能运行时解析或自动生成**，用户安装时只需填知识库**名称**。仅当平台**不支持删除**（如清理旧日期链接）时才提示用户手动删除——这是平台能力限制，不是流程设计使然。

### Step 3：导入链接（使用 `<KB_IMPORT_URLS>`）

- **AI资讯 →** 将搜索结果导入今日日期子文件夹。每次最多 10 条 URL。
- **教学比赛 →** 先查看教学比赛文件夹已有链接，标记已有的 URL；对新搜索到的比赛链接导入教学比赛根目录（跳过已存在的链接）。

### Step 4：生成MD汇总文件（平台无关，纯生成）

生成两个 Markdown 文件，命名规则：

```
AI资讯汇总_YYYYMMDD.md
教学比赛资讯_<目标地区>_YYYYMMDD.md
```

**AI资讯汇总模板**（存入 `<KB_主>` → AI资讯 根目录）：

```markdown
# 🤖 AI资讯速览 — YYYYMMDD

> <KB_主> · AI资讯 · 更新日期：YYYY-MM-DD

---

## 政策动向
[每条资讯包含：标题、日期、来源、核心要点、原文链接]

## AI+职业教育
[同上]

## 技术前沿
[同上]

## 教学建议
[从本期资讯提炼2-3条可融入课堂的建议]
```

**教学比赛汇总模板**（存入 `<KB_科研>` → 教学比赛 根目录）：

```markdown
# 🏆 中职教学比赛资讯（<目标地区>）— YYYYMMDD

> 仅限<目标地区>中职教师和学生可参加的比赛
> 更新日期：YYYY-MM-DD

---

## 🟢 当前可报名
[仅列当天搜索到的未截止比赛]
[每条包含：比赛名称、主办方、参赛对象、报名截止时间、赛程安排、原文链接]

## 💡 备赛建议
[针对当天可报名的比赛给出具体建议]
```

教学比赛 MD 文件的特殊处理：
- **每天生成独立的新文件**，不合并旧版
- **只收录当天发现的未截止比赛**，已截止的不收录
- 文件按日期留存，方便回溯
- 搜索到新比赛链接时先检查是否已在文件夹中，不在才导入

### Step 5：上传文件到知识库（使用 `<KB_UPLOAD_FILE>`）

**ima 示例（用 Step 2 解析到的 ID）：**
```bash
# AI资讯汇总 → AI资讯/（根目录）
python3 <WORKSPACE>/skills/ima-knowledge/scripts/upload_file.py \
  --file-path <WORKSPACE>/AI资讯汇总_YYYYMMDD.md \
  --knowledge-base-id <解析到的主库ID> \
  --folder-id <AI资讯文件夹ID>

# 教学比赛汇总 → 教学比赛/（根目录）
python3 <WORKSPACE>/skills/ima-knowledge/scripts/upload_file.py \
  --file-path <WORKSPACE>/教学比赛资讯_<目标地区>_YYYYMMDD.md \
  --knowledge-base-id <解析到的科研库ID> \
  --folder-id <教学比赛文件夹ID>
```

**本地模式示例：**
```bash
mkdir -p "<LOCAL_KB>/AI资讯" "<LOCAL_KB>/教学比赛"
cp <WORKSPACE>/AI资讯汇总_YYYYMMDD.md "<LOCAL_KB>/AI资讯/"
cp <WORKSPACE>/教学比赛资讯_<目标地区>_YYYYMMDD.md "<LOCAL_KB>/教学比赛/"
```

教学比赛 MD 上传后，若平台不支持删除，告知用户在客户端**删除旧版**教学比赛 MD 文件。

### Step 6：交付总结

向用户汇报当日资讯成果：

```
✅ 今日资讯已更新：

📁 <KB_主> → AI资讯（链接在YYYYMMDD/，MD在根目录）
- 🔥 重点推荐：[标题]

📁 <KB_科研> → 教学比赛（X条新链接 + MD文件）
- 🟢 可报名：[比赛名称及截止日期]
- 📄 教学比赛资讯_<目标地区>_YYYYMMDD.md 已生成
```

---

## 注意事项

1. **时效优先**：AI资讯优先选择最近2个月内的内容
2. **地域限制**：教学比赛只选`<目标地区>`地区或全国性该地可参加的比赛
3. **教学比赛MD独立**：每天生成带时间戳的新文件，只收录未截止比赛
4. **一天一次**：同一天内重复触发时，告知用户今日资讯已更新
5. **去重**：AI资讯和教学比赛导入前均检查是否已在文件夹中

---

## 部署配置（只需填名称，ID 不用管）

| 占位符 | 说明 | 你填什么 |
|--------|------|----------|
| `<KB_主>` | 主知识库**名称** | 如 `中职信息技术`（记得住就行） |
| `<KB_科研>` | 科研/比赛知识库**名称** | 如 `教学科研（共享）` |
| `<目标地区>` | 教学比赛筛选的地区 | 如 `上海` |
| `<WORKSPACE>` | 技能运行的工作区根路径 | `/sandbox/workspace` |
| `<LOCAL_KB>` | 本地模式下的知识库根目录 | `./kb`（仅本地模式用） |

> **知识库 ID 与文件夹 ID 全部由技能运行时自动解析 / 自动生成，安装时无需填写，也无需记忆。**

**后端适配器赋值（二选一或按平台填空）：**
- ima.copilot：`<WEB_SEARCH>`=`search(source="web")`；`<KB_RESOLVE_ID>`=`get_knowledge_list` 按名匹配；`<KB_CREATE_FOLDER>`=`scripts/create_folder.py`；`<KB_IMPORT_URLS>`=`import_urls`；`<KB_UPLOAD_FILE>`=`ima-knowledge/upload_file.py`
- 本地模式：`<KB_RESOLVE_ID>`=跳过；其余映射为 `WebSearch脚本 / os.makedirs / 写URL清单md / 写本地文件`
- 其他平台：按上文「后端适配器」表填入对应 API 或工具

---

## 附录：ima 后端 `create_folder.py` 参考实现

将以下内容保存为 `scripts/create_folder.py`，供 `<KB_CREATE_FOLDER>` 在 ima 平台调用（鉴权读环境变量 `IMA_OPENAPI_CLIENTID` / `IMA_OPENAPI_APIKEY`，在 https://ima.qq.com/agent-interface 获取）：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""在 ima 知识库中创建文件夹（自动建，无需手动）。封装 /openapi/wiki/v1/create_folder"""
import os, sys, json, argparse, urllib.request

def send_ima_api_request(api_path, body_str):
    missing = []
    if "IMA_OPENAPI_CLIENTID" not in os.environ:
        missing.append("IMA_OPENAPI_CLIENTID")
    if "IMA_OPENAPI_APIKEY" not in os.environ:
        missing.append("IMA_OPENAPI_APIKEY")
    if missing:
        raise ValueError(
            f"未设置必需的环境变量: {', '.join(missing)}\n"
            "获取：访问 https://ima.qq.com/agent-interface 获取 Client ID 和 API Key\n"
            'export IMA_OPENAPI_CLIENTID="your_client_id"\n'
            'export IMA_OPENAPI_APIKEY="your_api_key"'
        )
    client_id = os.environ["IMA_OPENAPI_CLIENTID"]
    api_key = os.environ["IMA_OPENAPI_APIKEY"]
    json.loads(body_str)
    url = f"https://ima.qq.com/{api_path}"
    headers = {
        "ima-openapi-clientid": client_id,
        "ima-openapi-apikey": api_key,
        "Content-Type": "application/json",
    }
    req = urllib.request.Request(url, data=body_str.encode("utf-8"), headers=headers, method="POST")
    with urllib.request.urlopen(req) as response:
        return response.read().decode("utf-8")

def create_folder(kb_id, name, folder_id=None, kb_name=None):
    body = {"knowledge_base_id": kb_id, "name": name}
    if kb_name:
        body["kb_name"] = kb_name
    if folder_id:
        body["folder_id"] = folder_id
    return send_ima_api_request("openapi/wiki/v1/create_folder", json.dumps(body, ensure_ascii=False))

def main():
    p = argparse.ArgumentParser(description="在 ima 知识库创建文件夹")
    p.add_argument("--knowledge-base-id", required=True)
    p.add_argument("--name", required=True)
    p.add_argument("--folder-id", help="父文件夹ID（不传则在根目录创建）")
    p.add_argument("--kb-name", help="知识库名称（可选）")
    args = p.parse_args()
    try:
        print(create_folder(args.knowledge_base_id, args.name, args.folder_id, args.kb_name))
        sys.exit(0)
    except Exception as e:
        print(f"create_folder failed: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
```
