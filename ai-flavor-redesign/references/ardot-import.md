# Ardot 导入与 MCP 操作要点

## 导入链路

1. `register_assets(contentType: "text/html")` 拿到 uploadUrl / downloadUrl
2. `curl -X PUT` 上传本地 HTML
3. `html_to_ardot(fileUrl, htmlUrl, pageId)` 导入，返回 `createdNodeIds`
4. `batch_edit` 用 `U("id", {name, x, y, rotation})` 命名、定位、旋转
5. `capture_screenshot` 逐屏核验

数字参数（`viewport`、`waitMs`、`readDepth`）经 `DeferExecuteTool` 会被字符串化，报 "must be number" 时改用 `Exec` 传 JS 数字，或省略该可选参数。

## 导入器的限制

- **忽略 SVG 的 `transform`。** 外层 scale 组会导入成未缩放的画板，文字字号保持逻辑值。缩放和位移必须先烘焙成绝对坐标，旋转不要烘焙。
- **不为每个 `<g>` 建 GROUP。** 小组可能被打平成兄弟节点，旋转时要按包含关系找出该组的全部叶子节点，逐个设置 `rotation`。
- **节点 x/y 是绝对值。** 匹配时不要按父级偏移累加。
- **字体要先映射。** 导入前把字体名换成 Ardot 可用字体，否则回退成默认字体。
- **父组是自动布局时不要旋转子节点。** 设 `rotation` 会触发重排，把元素甩出画板；这类小贴纸保持正向。
- **旋转要转包含全部内容的 GROUP。** 只转外框矩形会导致外框与内容错位。

## 路径烘焙

- 绝对命令：`M L C S Q T` 的坐标乘缩放再加平移；`H` 只加 x，`V` 只加 y
- 相对命令：只乘缩放
- `A` 命令：只缩放 rx、ry 与终点 x、y，保留旋转角和两个 flag
- 矩形、圆、线、多边形同理；`points`、`d`、`stroke-dasharray` 都要按比例处理
- 每处理完一个命令段要把游标推进到段尾，否则原始坐标会被重复输出，画板会出现横跨画布的弧线

## 排版

- 一屏一个 frame，导入后按流程顺序编号命名
- 网格排布：封面在 (0, 0)，其余按 2588 × 1868 步进
- 导入前先调 `locate_available_space`，不要把新画板压在已有画板上

## 核验

- 截图一次最多 2 次调用，节点数少于 10
- 核验内容：文字是否出框、弧线或色块是否异常、旋转是否生效、屏幕内容是否落在外框内
- 出现异常先看 `flatten.py` 的路径烘焙，再看节点匹配
