from pathlib import Path
import atexit
import shutil
import tempfile

import numpy as np
import matplotlib.pyplot as plt
from fontTools.ttLib import TTCollection
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle
from matplotlib.font_manager import FontProperties

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets" / "charts"
OUT.mkdir(parents=True, exist_ok=True)
FONT_TMP = Path(tempfile.mkdtemp(prefix="int6140-chart-fonts-"))
atexit.register(shutil.rmtree, FONT_TMP, ignore_errors=True)


def noto_sc_font(path, bold=False):
    """Extract the Simplified Chinese face instead of defaulting to TTC face 0 (JP)."""
    collection = TTCollection(str(path), lazy=True)
    for font in collection.fonts:
        if font["name"].getDebugName(1) == "Noto Sans CJK SC":
            suffix = "-Bold.otf" if bold else "-Regular.otf"
            extracted = FONT_TMP / f"NotoSansCJKSC{suffix}"
            if not extracted.exists():
                font.save(str(extracted))
            return FontProperties(fname=str(extracted))
    raise RuntimeError(f"Noto Sans CJK SC was not found in {path}")


def load_font(bold=False):
    noto = Path("/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc" if bold else "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
    if noto.exists():
        return noto_sc_font(noto, bold=bold)

    candidates = [
        Path("C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"),
        Path("/System/Library/Fonts/PingFang.ttc"),
        Path("/System/Library/Fonts/STHeiti Medium.ttc" if bold else "/System/Library/Fonts/STHeiti Light.ttc"),
    ]
    for candidate in candidates:
        if candidate.exists():
            return FontProperties(fname=str(candidate))
    return FontProperties(family="Microsoft YaHei", weight="bold" if bold else "normal")


REG = load_font()
BOLD = load_font(bold=True)
BG = "#F4EFDC"
INK = "#121212"
ORANGE = "#D55930"
GREEN = "#224E37"
GOLD = "#9B702C"
MUTED = "#625F56"
PALE = "#F8F5E9"


def canvas(width=14, height=8):
    fig = plt.figure(figsize=(width, height), dpi=160, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 100)
    ax.axis("off")
    return fig, ax


def text(ax, x, y, value, size=12, color=INK, bold=False, ha="left", va="center", **kwargs):
    return ax.text(x, y, value, fontsize=size, color=color, fontproperties=BOLD if bold else REG,
                   ha=ha, va=va, linespacing=1.5, **kwargs)


def rounded(ax, x, y, w, h, fill=PALE, edge=MUTED, radius=0.8, lw=1.2):
    patch = FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.25,rounding_size={radius}",
                           linewidth=lw, edgecolor=edge, facecolor=fill)
    ax.add_patch(patch)
    return patch


def footer(ax, note="资料来源：作者分析；使用Python（matplotlib）绘制。"):
    text(ax, 4, 3.2, note, size=9.5, color=MUTED, va="bottom")


def save(fig, filename):
    fig.savefig(OUT / filename, dpi=180, facecolor=BG)
    plt.close(fig)


def radar_chart():
    labels = ["业务与合规", "AI输出审核", "数据分析", "异常协调", "客户与跨文化沟通", "培训与知识分享"]
    values = [5, 4, 3, 5, 4, 4]
    angles = np.linspace(0, 2 * np.pi, len(labels), endpoint=False).tolist()
    values_closed = values + values[:1]
    angles_closed = angles + angles[:1]
    fig = plt.figure(figsize=(11, 8.5), dpi=180, facecolor=BG)
    ax = fig.add_subplot(111, polar=True, facecolor=BG)
    ax.set_theta_offset(np.pi / 2)
    ax.set_theta_direction(-1)
    ax.set_xticks(angles)
    ax.set_xticklabels(labels, fontproperties=REG, fontsize=12, color=INK)
    ax.tick_params(axis="x", pad=20)
    ax.set_ylim(0, 5)
    ax.set_yticks([1, 2, 3, 4, 5])
    ax.set_yticklabels(["1", "2", "3", "4", "5"], fontproperties=REG, fontsize=9, color=MUTED)
    ax.grid(color="#B8B09C", linewidth=0.8, alpha=0.8)
    ax.spines["polar"].set_color("#B8B09C")
    ax.plot(angles_closed, values_closed, color=ORANGE, linewidth=2.4)
    ax.fill(angles_closed, values_closed, color=ORANGE, alpha=0.17)
    ax.scatter(angles, values, color=GREEN, s=45, zorder=3)
    for angle, value in zip(angles, values):
        ax.text(angle, value + 0.32, str(value), fontproperties=BOLD, fontsize=11,
                color=GREEN, ha="center", va="center")
    fig.text(0.5, 0.965, "未来货代岗位关键能力重要性", fontproperties=BOLD,
             fontsize=23, color=INK, ha="center", va="top")
    fig.text(0.5, 0.91, "1—5分表示作者判断的相对重要性，不是个人标准化测评结果",
             fontproperties=REG, fontsize=11.5, color=MUTED, ha="center", va="top")
    fig.text(0.5, 0.035, "资料来源：作者依据行业分析与职业规划整理；使用Python（matplotlib）绘制。",
             fontproperties=REG, fontsize=9.5, color=MUTED, ha="center")
    fig.subplots_adjust(top=0.82, bottom=0.12, left=0.12, right=0.88)
    save(fig, "01-capability-radar.png")


def workflow_chart():
    fig, ax = canvas(16, 8.5)
    text(ax, 4, 94, "AI将重复信息处理嵌入流程，但关键责任仍由人承担", size=23, bold=True)
    text(ax, 4, 87.5, "传统货代流程与AI增强流程对比", size=12.5, color=MUTED)
    stages = [
        ("询价与报价", "人工查找价格\n舱位与附加费", "AI汇总信息\n人工确认报价"),
        ("订舱", "人工选择并联系\n承运商", "AI辅助比较\n人工确认订舱"),
        ("单证", "人工录入并\n反复核对字段", "AI提取与查漏\n人工审核异常"),
        ("报关协调", "人工整理资料\n沟通申报要求", "AI辅助检索\n人工负责合规"),
        ("轨迹跟踪", "人工切换系统\n查询运输状态", "AI持续查询\n推送异常预警"),
        ("异常处理", "凭经验协调\n多方解决方案", "AI提供建议\n人主导协调"),
        ("客户通知", "人工撰写并\n发送进度说明", "AI生成初稿\n人工审核发送"),
        ("结算", "人工核对费用\n并完成结算", "AI辅助对账\n人工确认责任"),
    ]
    left, total_w, gap = 12, 84, 0.8
    w = (total_w - gap * 7) / 8
    xs = [left + i * (w + gap) for i in range(8)]
    text(ax, 4, 68, "传统\n流程", size=13, bold=True, ha="center")
    text(ax, 4, 36, "AI增强\n流程", size=13, bold=True, ha="center", color=GREEN)
    for i, (stage, traditional, enhanced) in enumerate(stages):
        x = xs[i]
        text(ax, x + w / 2, 78.5, stage, size=11.5, bold=True, ha="center")
        rounded(ax, x, 57, w, 15, fill=PALE, edge="#8B8578")
        text(ax, x + w / 2, 64.5, traditional, size=10.2, ha="center")
        rounded(ax, x, 25, w, 17, fill="#E9EEDF", edge=GREEN)
        text(ax, x + w / 2, 33.5, enhanced, size=10.2, ha="center", color=GREEN)
        if i < 7:
            ax.add_patch(FancyArrowPatch((x + w + 0.12, 64.5), (xs[i + 1] - 0.12, 64.5),
                                         arrowstyle="-|>", mutation_scale=11, color="#8B8578", linewidth=1))
            ax.add_patch(FancyArrowPatch((x + w + 0.12, 33.5), (xs[i + 1] - 0.12, 33.5),
                                         arrowstyle="-|>", mutation_scale=11, color=GREEN, linewidth=1))
    ax.add_patch(Rectangle((12, 13), 2.2, 2.2, facecolor="#E9EEDF", edgecolor=GREEN))
    text(ax, 15, 14.1, "AI参与或辅助", size=10, color=GREEN)
    ax.add_patch(Rectangle((29, 13), 2.2, 2.2, facecolor=PALE, edgecolor="#8B8578"))
    text(ax, 32, 14.1, "人工执行或最终负责", size=10, color=MUTED)
    footer(ax)
    save(fig, "02-workflow-comparison.png")


def task_matrix_chart():
    fig, ax = canvas(14, 9)
    text(ax, 4, 94, "货代任务不是整体消失，而是在三类人机分工中重新分配", size=22, bold=True)
    text(ax, 4, 87, "任务重塑矩阵：从“岗位是否被替代”转向“任务由谁承担”", size=12, color=MUTED)
    columns = [
        ("AI可自动处理", ORANGE, ["单证字段提取", "运输状态查询", "标准进度通知", "常规资料归类"]),
        ("AI辅助、人工复核", GOLD, ["报价说明初稿", "单证缺漏检查", "异常方案建议", "客户邮件草稿"]),
        ("人类主导", GREEN, ["合规责任判断", "价格与关系谈判", "复杂异常协调", "客户信任维护"]),
    ]
    x_positions = [4, 36.3, 68.6]
    for (title, color, tasks), x in zip(columns, x_positions):
        rounded(ax, x, 75, 27.4, 7, fill=color, edge=color)
        text(ax, x + 13.7, 78.5, title, size=13.5, color="#FFFFFF", bold=True, ha="center")
        for j, task in enumerate(tasks):
            y = 60.5 - j * 12.5
            rounded(ax, x, y, 27.4, 9, fill=PALE, edge=color)
            text(ax, x + 13.7, y + 4.5, task, size=13, ha="center", color=INK)
    text(ax, 4, 8, "判断原则：风险越高、责任越复杂、关系越敏感，越需要清晰的人工主导与复核。",
         size=11, color=MUTED)
    footer(ax)
    save(fig, "03-task-matrix.png")


def service_blueprint_chart():
    fig, ax = canvas(16, 10)
    text(ax, 4, 95, "“AI协作护航计划”把技术、责任、学习与福祉放进同一套机制", size=22, bold=True)
    text(ax, 4, 89, "服务蓝图：从任务诊断到试点、反馈与推广", size=12, color=MUTED)
    stages = ["任务诊断", "流程试点", "员工反馈", "调整推广"]
    lanes = ["员工", "主管", "AI系统", "培训机制"]
    content = [
        ["提出真实痛点\n参与任务诊断", "执行AI辅助任务\n保留人工复核", "匿名反馈负荷\n上报AI错误", "参与复盘\n提出改进建议"],
        ["确认痛点与边界\n选择试点团队", "明确审核责任\n观察工作负荷", "无惩罚处理上报\n调整排班与分工", "评估效率与福祉\n决定是否推广"],
        ["整理任务数据\n识别重复环节", "生成报价初稿\n查询并生成通知", "记录AI参与环节\n保留审核轨迹", "更新规则与模板\n保留版本记录"],
        ["识别技能缺口\n制定微学习目标", "开展情境练习\n同伴导师反馈", "再次评估能力\n分享典型案例", "更新人机协作SOP\n形成内部微课程"],
    ]
    lane_colors = [ORANGE, GOLD, GREEN, MUTED]
    left, top = 17, 80
    col_w, row_h = 19.5, 16.2
    for i, stage in enumerate(stages):
        x = left + i * col_w
        text(ax, x + col_w / 2, 84.5, stage, size=13, bold=True, ha="center")
    for r, lane in enumerate(lanes):
        y = top - (r + 1) * row_h
        rounded(ax, 4, y, 10.5, row_h - 1.2, fill=lane_colors[r], edge=lane_colors[r])
        text(ax, 9.25, y + (row_h - 1.2) / 2, lane, size=12.5, color="#FFFFFF", bold=True, ha="center")
        for c in range(4):
            x = left + c * col_w
            rounded(ax, x, y, col_w - 1.2, row_h - 1.2, fill=PALE, edge=lane_colors[r], radius=0.45, lw=1.1)
            text(ax, x + (col_w - 1.2) / 2, y + (row_h - 1.2) / 2, content[r][c],
                 size=10.7, ha="center")
    text(ax, 4, 8, "福祉底线：培训安排在工作时间内；脉搏调查自愿、匿名、团队层面；福祉数据不用于个人绩效惩罚。",
         size=10.7, color=MUTED)
    footer(ax)
    save(fig, "04-service-blueprint.png")


def roadmap_chart():
    fig, ax = canvas(15, 8.5)
    text(ax, 4, 94, "未来1—2年：每一步都留下可检查的成果证据", size=23, bold=True)
    text(ax, 4, 87.5, "个人职业适应性行动时间轴", size=12.5, color=MUTED)
    items = [
        ("0—3个月", "理解工具与任务", "学习生成式AI与智能体工作流\n梳理岗位高频重复任务", "技能差距清单", ORANGE),
        ("3—6个月", "完成单点原型", "选择报价、单证或通知场景\n记录效率、错误与使用感受", "原型与测试记录", GOLD),
        ("6—12个月", "沉淀团队知识", "整理人机协作SOP或微课程\n在团队分享并收集反馈", "SOP或内部微课程", GREEN),
        ("12—24个月", "支持职业转型", "积累人机协作项目案例\n连接业务、技术与员工培训", "可展示的项目作品集", MUTED),
    ]
    xs = [4, 28, 52, 76]
    ax.plot([7, 94], [68, 68], color="#9C9586", linewidth=2)
    for x, (period, goal, action, evidence, color) in zip(xs, items):
        ax.scatter([x + 2], [68], s=180, color=color, zorder=3, edgecolor=BG, linewidth=2)
        text(ax, x, 77, period, size=15, bold=True, color=color)
        text(ax, x, 59.5, goal, size=14, bold=True)
        rounded(ax, x, 26, 20, 28, fill=PALE, edge=color)
        text(ax, x + 10, 45, action, size=11.2, ha="center", va="center")
        text(ax, x + 10, 31.5, "成果证据", size=9.5, color=MUTED, ha="center")
        text(ax, x + 10, 21.5, evidence, size=11.5, bold=True, ha="center", color=color)
    text(ax, 4, 10.5, "路线图为未来规划，不将尚未完成的原型、课程或项目写成既有成果。", size=10.8, color=MUTED)
    footer(ax)
    save(fig, "05-career-roadmap.png")


if __name__ == "__main__":
    radar_chart()
    workflow_chart()
    task_matrix_chart()
    service_blueprint_chart()
    roadmap_chart()
    print(f"Generated 5 charts in {OUT}")
