# Knowledge OS Mobile 0.1

这是针对原 `anki_knowledge_os/incremental_reading_2` 的独立移动端 PWA 原型，不是原插件的完整移植或 Anki 官方客户端。无需后端、第三方 JS 库或 API 密钥。

## 使用

- 电脑上解压后用浏览器打开 `index.html` 可体验主体功能；file:// 下存储行为因浏览器而异。
- 正式手机安装：把整个目录部署至可信的 HTTPS 静态站点（例如自己的静态网站）。不要把个人资料或备份文件上传到站点目录。Android Chrome 打开站点菜单，选择安装应用/添加到主屏幕；iPhone Safari 打开分享菜单，选择添加到主屏幕。首次打开后，Service Worker 设计为缓存应用文件供离线使用；需要实际设备验证。
- 本地开发：在目录运行 `python -m http.server 8000`，在电脑访问 `http://localhost:8000`。普通局域网 HTTP 不满足手机安装所需的安全上下文，手机部署应使用 HTTPS。
- 首页“载入电路学习示例”可体验电路资料、递归摘录、知识节点和卡片。

## 功能映射与差异

- 原 `core/scheduler.py`：采用实际代码中的分数（优先级、逾期、摘录、反复延期与重复阅读），保留 Soon/Later/Postpone/Skip/Done/Archive 以及优先级分层延期。修正原代码把优先级 0 当成 50 的问题。超额延期需手动确认触发，避免仅查看队列就改动到期日期。
- `core/models.py`：来源树、父子摘录、阅读间隔、进度（滚动位置近似恢复）；移动端以一条纯文本主题代表一个来源，不保留所有原始数据库表。
- `core/concepts.py`：独立的层级知识树、资料关联及继承；暂不支持 Cytoscape 自由拖拽图谱、任意边、复杂重构。
- `core/readiness.py`：保留理解、问题、回忆和制卡状态；回忆答案在主动揭晓前隐藏。部分状态简化，允许直接制卡。
- `anki/note_creator.py`：独立的问答卡与基础 Cloze 卡；卡片可以回溯到本机主题。未接入 Anki API；卡片调度为简化的 1/2/4 天起步倍增算法，不是 Anki FSRS。再次评分最短为次日。支持分开导出问答与挖空 TSV，在 Anki 中分别选择 Basic/Cloze 笔记类型，字段映射为 Front/Back 或 Text/Back Extra。TSV 不包含学习历史。
- 支持纯文本与 Markdown 原文导入、手动粘贴与多层摘录。尚无 PDF、EPUB、HTML 富文本渲染、图片和精确原文锚点。
- 数据存放在浏览器 localStorage，未实现云同步、加密或数据库级事务。浏览器可能清理数据或达到容量上限。请定期导出 JSON 备份。

## 从桌面原插件迁移部分数据（可选）

源码 ZIP 中没有 `ir.db`，只有其他 linkInfo.db 备份；需要从正在使用的桌面 Anki 配置文件目录取得真实的 `ir2/ir.db`。建议退出 Anki 后复制数据库，再运行：

```
python migrate_ir.py /path/to/ir.db mobile-backup.json
```

然后将 JSON 传到手机，在应用“管理 → 恢复 JSON”中选择。恢复会覆盖当前移动端数据，先备份。转换仅保留阅读主题、层级摘录、基础调度、概念树及理解状态，不能迁移 Anki 卡片/复习历史、图片、原文锚点、图谱任意边等；暂停主题映射为归档，HTML 转纯文本。转换脚本以只读方式打开数据库，不修改原数据。尚未用用户真实 ir.db 验证。

## 验证范围

在 Chromium 模拟 390×844 手机视口的隔离页面中，用内存模拟 localStorage，验证了示例加载、递归摘录、Later 调度、隐藏/显示回忆答案、问答制卡、卡片评分、知识节点创建和 JSON 导出。没有运行时 JS 错误。环境阻止直接访问本机 HTTP 与 file://，因此没有验证真实持久化、离线 Service Worker、PWA 安装、手机原生选择文本及真机表现。未生成 APK/IPA。
