# YTS 网红管理系统

AliExpress 韩国网红营销团队共享系统，数据存**钉钉宜搭**（全生命周期：挖掘 → 邮件 → 活动履约 → 下单/收货/拍摄 → 审核 → 闭环）。

## 文件说明

| 文件 | 作用 |
|------|------|
| `yts_main_app.py` | 管理站主程序（首页看板 / 挖掘 / 活动履约 / 数据分析） |
| `yts_review_app.py` | 审核站（审核同学专用，独立部署） |
| `yts_theme.py` | 裸粉极简主题 + 卡片表格 + 日程 Timeline 组件（含 iframe 跳转脚本） |
| `yts_timeline.py` | 日程里程碑模型：日期解析 / 到期判定 / 中韩双语催稿文案（纯逻辑，无 UI 无网络） |
| `yts_deadline_push.py` | 日程 T-1 天钉钉群汇总提醒（GitHub Actions 定时跑） |
| `yts_daily_push.py` | 每日待审核 / 待投放清单推送（GitHub Actions 定时跑） |
| `yts_notify.py` | 钉钉通知双通道：群机器人（加签 webhook）+ 个人待办（OpenAPI） |
| `yts_yida_store.py` | 业务层入口（2026-11 起强制走 Supabase，宜搭实现仅保留接口兼容） |
| `yts_supabase_store.py` | 数据层：Supabase REST 读写 `public.collabs`，含 `timeline` JSONB 日程列 |
| `yts_store.py` | 本地 JSON 兜底数据层（无凭证时演示用，接口同上） |
| `app_demo.py` | 入口接力文件（Cloud 主站入口名固定，exec 执行 `yts_main_app.py`） |
| `app_review.py` | 入口接力文件（审核站入口，exec 执行 `yts_review_app.py`） |

## 日程 Timeline 与到期提醒

每位在履约网红（一个网红 × 一个上线月份）可配一组里程碑节点，存在 `collabs.timeline`
（JSONB）。默认五段：제품 선정 및 구매 → 가편본 전달 → 가편본 피드백 → 최종본 전달 → 업로드。

- **详情页一分为二**：左＝基本信息（报价 / 月份 / 粉丝 / 垂类 / 播放 / 交稿截止 / 邮箱），
  右＝日程 Timeline 竖式卡（逾期标红、7 天内标琥珀、완료 打勾划线）。
- **编辑日程**：一行一个节点，日期支持 `12/20`、`11/23~11/25`、`2026-12-20`、`12월 20일`；
  不写年份时按上线月份补年。
- **催稿文案**：选节点 → 生成中韩双语邮件正文 → 可改 → `mailto:` 预填收件人/主题/正文
  直接落到本机邮件客户端，或复制文本框内容手动发送。
- **T-1 天提醒**：`.github/workflows/deadline-reminder.yml` 每天北京时间 10:00 扫全库，
  把「明天到期 + 近 14 天内逾期」的节点汇总成一条钉钉群消息，按负责人分组并 @ 对应运营。
  勾了 완료 的节点不再提醒。

上线前需要执行一次建列 SQL（Supabase → SQL Editor）：

```sql
ALTER TABLE public.collabs
  ADD COLUMN IF NOT EXISTS timeline jsonb DEFAULT '[]'::jsonb;
```

没建列时页面能正常读，保存日程会提示建列语句；定时作业读不到该列会当成"没有日程"跳过，不报错。


## 本地运行

```bash
pip3 install -r requirements.txt
streamlit run yts_main_app.py        # 管理站
streamlit run yts_review_app.py      # 审核站
```

凭证按优先级自动选择：

1. `st.secrets` / 环境变量 `YIDA_APP_KEY`、`YIDA_APP_SECRET`（Cloud 用 Secrets 配置）
2. 同目录 `yida_config_local.py`（本地开发，不入 git）
3. 都没有 → 自动降级为本地 JSON 演示数据

## Streamlit Cloud 部署

- 主站：入口文件固定 `app_demo.py`（平台不允许改名，故用 exec 接力）
- 审核站：同仓库另建一个 App，入口同样 `app_review.py` 接力
- Secrets 配置：`YIDA_APP_KEY`、`YIDA_APP_SECRET`（钉钉开放平台应用凭证）

## 设计约定

- 活动模型：一个网红 × 一个活动 = 一条宜搭记录（复合键 upsert）
- 挖掘人身份门：活动履约进入前必选「我是谁」，名字写入 URL 参数 `rec`（iframe 跳转刷新不丢）
- 审核记录只增不减；审核站独立 App + 独立 Secrets
- 给网红的视频脚本只给框架（创作方向 + 必须包含元素 + 参考话术），不写逐字稿
