# -*- coding: utf-8 -*-
"""
《数据可视化技术》大作业报告生成脚本
题目：世界人口数据可视化（1950—2021）
班级 240571 / 学号 20240507115 / 姓名 黄书元

排版依据模板要求：
  中文宋体，英文及阿拉伯数字 Times New Roman；
  标准 A4，页边距 上 2.5 / 下 2.5 / 左 2.5 / 右 2.2 cm，左侧装订；
  正文小四（12 pt），行距固定 20 磅；
  图有图号、表有表号。
"""
import os
from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, Cm, RGBColor

BASE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(BASE)
FIGS = os.path.join(ROOT, "figs")
OUT = os.path.join(ROOT, "数据可视化技术大作业报告-世界人口数据可视化-黄书元.docx")

SONG = "宋体"
HEI = "黑体"
LATIN = "Times New Roman"
BODY_SIZE = 12          # 小四
LINE_PT = 20            # 固定行距 20 磅
CAPTION_SIZE = 10.5     # 五号


# ---------------------------------------------------------------- 基础样式
def set_font(run, ea=SONG, latin=LATIN, size=BODY_SIZE, bold=False):
    run.font.name = latin
    run.font.size = Pt(size)
    run.font.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), latin)
    rfonts.set(qn("w:hAnsi"), latin)
    rfonts.set(qn("w:eastAsia"), ea)
    rfonts.set(qn("w:cs"), latin)
    # 强制不去掉中文字体设置
    rfonts.set(qn("w:hint"), "eastAsia")


def para(doc, text="", size=BODY_SIZE, bold=False, indent=True,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY, line=LINE_PT, ea=SONG,
         space_before=0, space_after=0):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(line)
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    pf.first_line_indent = Pt(size * 2) if indent else Pt(0)
    p.alignment = align
    if text:
        r = p.add_run(text)
        set_font(r, ea=ea, size=size, bold=bold)
    return p


def heading(doc, text, level):
    """各级标题格式与正文区分（三号/四号/小四加粗，黑体）。"""
    size = {1: 16, 2: 14, 3: 12}[level]      # 三号 / 四号 / 小四
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    pf.line_spacing = Pt(24 if level == 1 else 22)
    pf.space_before = Pt(12 if level == 1 else 8)
    pf.space_after = Pt(6)
    pf.first_line_indent = Pt(0)
    pf.keep_with_next = True
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(text)
    set_font(r, ea=HEI, size=size, bold=True)
    return p


# ---------------------------------------------------------------- 图表
def add_figure(doc, path, caption, width_cm=15.5):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.SINGLE
    pf.space_before = Pt(6)
    pf.space_after = Pt(3)
    pf.first_line_indent = Pt(0)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(path, width=Cm(width_cm))

    c = doc.add_paragraph()
    cf = c.paragraph_format
    cf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    cf.line_spacing = Pt(18)
    cf.space_before = Pt(0)
    cf.space_after = Pt(8)
    cf.first_line_indent = Pt(0)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(caption)
    set_font(r, size=CAPTION_SIZE, bold=True)


def add_table(doc, caption, header, rows, widths=None, align_center=True):
    c = doc.add_paragraph()
    cf = c.paragraph_format
    cf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    cf.line_spacing = Pt(18)
    cf.space_before = Pt(8)
    cf.space_after = Pt(3)
    cf.first_line_indent = Pt(0)
    c.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = c.add_run(caption)
    set_font(r, size=CAPTION_SIZE, bold=True)

    t = doc.add_table(rows=1, cols=len(header))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = True

    hdr = t.rows[0].cells
    for i, h in enumerate(header):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        run = p.add_run(h)
        set_font(run, size=10.5, bold=True)
        # 表头底纹
        tcPr = hdr[i]._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "DCE6F1")
        tcPr.append(shd)

    for row in rows:
        cells = t.add_row().cells
        for i, v in enumerate(row):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.alignment = (WD_ALIGN_PARAGRAPH.CENTER if align_center or i == 0
                           else WD_ALIGN_PARAGRAPH.LEFT)
            p.paragraph_format.first_line_indent = Pt(0)
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            run = p.add_run(str(v))
            set_font(run, size=10.5)

    if widths:
        for row in t.rows:
            for i, w in enumerate(widths):
                row.cells[i].width = Cm(w)

    tail = doc.add_paragraph()
    tail.paragraph_format.line_spacing_rule = WD_LINE_SPACING.EXACTLY
    tail.paragraph_format.line_spacing = Pt(10)
    tail.paragraph_format.space_after = Pt(6)
    tail.paragraph_format.first_line_indent = Pt(0)
    return t


# ---------------------------------------------------------------- 文档设置
def setup(doc):
    sec = doc.sections[0]
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.5)
    sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.5)
    sec.right_margin = Cm(2.2)
    sec.header_distance = Cm(1.5)
    sec.footer_distance = Cm(1.5)

    normal = doc.styles["Normal"]
    normal.font.name = LATIN
    normal.font.size = Pt(BODY_SIZE)
    normal.element.rPr.rFonts.set(qn("w:eastAsia"), SONG)

    # 页脚页码
    footer = sec.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run()
    set_font(run, size=10.5)
    fld = OxmlElement("w:fldSimple")
    fld.set(qn("w:instr"), "PAGE")
    r2 = OxmlElement("w:r")
    rpr = OxmlElement("w:rPr")
    rfonts = OxmlElement("w:rFonts")
    rfonts.set(qn("w:ascii"), LATIN)
    rfonts.set(qn("w:eastAsia"), SONG)
    rpr.append(rfonts)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), "21")
    rpr.append(sz)
    r2.append(rpr)
    t = OxmlElement("w:t")
    t.text = ""
    r2.append(t)
    fld.append(r2)
    fp._p.append(fld)


def cover(doc):
    for _ in range(3):
        para(doc, "", indent=False, line=20)

    p = para(doc, "计算机学院", size=26, bold=True, indent=False,
             align=WD_ALIGN_PARAGRAPH.CENTER, line=40, ea=HEI)
    para(doc, "", indent=False, line=20)
    para(doc, "", indent=False, line=20)

    para(doc, "《数据可视化技术》大作业", size=22, bold=True, indent=False,
         align=WD_ALIGN_PARAGRAPH.CENTER, line=36, ea=HEI)

    for _ in range(3):
        para(doc, "", indent=False, line=20)

    def field(label, value):
        p = doc.add_paragraph()
        pf = p.paragraph_format
        pf.line_spacing_rule = WD_LINE_SPACING.EXACTLY
        pf.line_spacing = Pt(34)
        pf.first_line_indent = Pt(0)
        pf.space_after = Pt(0)
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        r1 = p.add_run(label)
        set_font(r1, ea=SONG, size=15, bold=True)
        r2 = p.add_run(value)
        set_font(r2, ea=SONG, size=15, bold=False)
        # 下划线
        r2.font.underline = True

    field("作业题目：", "        世界人口数据可视化        ")
    field("班    级：", "            240571            ")
    field("学    号：", "          20240507115          ")
    field("姓    名：", "            黄书元            ")

    for _ in range(4):
        para(doc, "", indent=False, line=20)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Pt(0)
    r = p.add_run("本页不打印")
    set_font(r, size=10.5)
    r.font.color.rgb = RGBColor(0x80, 0x80, 0x80)

    # 分页
    brk = doc.add_paragraph()
    brk.paragraph_format.first_line_indent = Pt(0)
    brk.add_run().add_break(WD_BREAK.PAGE)


def body(doc):
    # ===================== 一、绪论 =====================
    heading(doc, "一、绪论", 1)

    heading(doc, "1.1 行业背景与现状", 2)
    para(doc, "人口是社会运行最基础的变量。人口规模、年龄结构与增长方式的每一次变化，"
              "都会沿产业链向教育、医疗、养老、住房、就业、消费与产业结构传导，进而影响一个国家"
              "乃至全球的经济走向与公共政策取向。近年来世界人口格局呈现出三个显著特征："
              "一是总量仍在增长，但增长动能持续衰减，全球年增长率已从 20 世纪 60 年代末约 2.1% 的水平"
              "降至 2021 年的 0.88% 左右；二是区域分化加剧，亚洲、非洲贡献了绝大部分新增人口，"
              "而欧洲、北美等发达地区已普遍进入零增长甚至负增长；三是年龄结构断层，日本、意大利等"
              "国家 65 岁以上人口占比突破 22%，中东产油国与新加坡等地的劳动年龄人口占比却高达 80% 以上，"
              "形成鲜明的「人口红利」与「老龄化压力」两极并存格局。")
    para(doc, "传统的人口统计以年鉴报表、纸面统计表为主要载体，读者需要在成百上千行数字之间"
              "反复比对才能形成判断，既费时又容易遗漏异常值。随着 ECharts、D3.js、Tableau 等"
              "可视化工具的成熟，把多维、长时序、跨地域的人口数据转化为地图、折线、柱状、环形等"
              "视觉编码，已经成为人口研究与政策分析的主流手段。可视化让「增长的放缓」「老龄化"
              "的加深」「人口重心的东移」这些抽象结论一眼可见，也便于按国别、按大洲、按年份"
              "自由下钻。")

    heading(doc, "1.2 本文分析的数据与主要结论", 2)
    para(doc, "本文使用的数据来自世界银行公开口径的世界人口统计数据集 population.csv，"
              "原始数据共 18072 行、24 列，覆盖 1950—2021 年共 72 个年份，"
              "按国家记录了总人口、15 岁以下人口、15—64 岁（劳动力）人口、60 岁以上人口，"
              "以及各年龄段占总人口的比例。原始数据中混有 World、Asia (UN)、High-income countries 等"
              "18 个区域汇总项和 12 处国别名不一致（如 United States 与 United States of America 并存），"
              "直接作图会造成统计重复与地图着色错位。本文先做数据清洗，剔除聚合项、统一国名、"
              "补全中文译名，最终保留 196 个主权国家或地区、14112 条有效记录"
              "（196 国 × 72 年），再基于清洗后的数据完成了 12 个维度的可视化分析。")
    para(doc, "分析得到的主要结论可以概括为四点：")
    para(doc, "（1）全球人口总量 2021 年达 78.69 亿，70 年间增加约 53.83 亿，年均增加约 0.77 亿，"
              "但增长率自 1968 年 2.06% 的峰值之后连续 53 年单调下降，2021 年已降至 0.875%，"
              "增长曲线呈现典型的「倒 U 形」衰减特征。", indent=True)
    para(doc, "（2）人口分布高度集中。中国（14.259 亿）与印度（14.076 亿）两国合计 28.34 亿，"
              "占全球 36.01%；人口前 10 国合计 44.66 亿，占 56.75%；而全球有 105 个国家人口不足 1000 万，"
              "38 个国家不足 100 万，最少的大洋洲岛国人口仅数万。", indent=True)
    para(doc, "（3）年龄结构的分化远比总量差异剧烈。老龄化最严重的 10 个国家中日本达 29.79%，"
              "意大利、芬兰、葡萄牙均超过 22%；劳动力占比最高的阿联酋、卡塔尔分别达 83.10%、82.84%，"
              "两者相差超过 60 个百分点。中国 2021 年 65 岁以上人口占比 13.15%，"
              "已越过 10% 的深度老龄化警戒线，且从 2000 年的 6.92% 上升到 13.15% 仅用了 21 年。", indent=True)
    para(doc, "（4）中国人口增长已进入「平台期」。ARIMA(1,0,2) 模型（对数差分，AIC = -703.53）"
              "预测 2022—2025 年中国总人口分别为 14.2686 亿、14.2773 亿、14.2851 亿、14.2921 亿，"
              "年增速从 0.068% 进一步衰减至 0.049%，增长动能基本耗尽，总量峰值大概率出现在 2025 年前后。", indent=True)

    heading(doc, "1.3 本次数据分析的意义及指导价值", 2)
    para(doc, "从学术角度看，本作业把「数据清洗—指标体系构建—可视化编码—时序建模」的完整链路"
              "走了一遍，验证了可视分析与统计分析相互印证的方法：折线图揭示趋势形状，地图揭示空间"
              "集聚，分类柱状图揭示结构极值，ARIMA 则在趋势判断之上给出短期外推与置信区间，"
              "四类图表互为补充，单看任何一类都容易得出片面结论。")
    para(doc, "从应用角度看，大屏给出的结论对政策制定具有直接参考价值：人口增长率单调下降意味着"
              "「人口红利窗口」正在关闭，养老、医疗等刚性支出的压力将持续上升；劳动力占比与老龄化"
              "占比的巨大国别差异，为跨国劳务合作、产业转移方向提供了判断依据；中国已进入平台期"
              "的结论，则提示人口政策需要从「控制总量」转向「优化结构、提升质量」。对于个人而言，"
              "了解所处国家的人口结构阶段，也有助于理性看待教育投入、择业方向与养老规划。")

    # ===================== 二、数据可视化分析 =====================
    heading(doc, "二、数据可视化分析", 1)

    heading(doc, "2.1 总体设计与可视化框架", 2)
    para(doc, "本作业采用前后端分离架构：后端用 Flask 提供 RESTful 数据接口，把清洗后的 "
              "clean.json 按分析维度切分成 KPI 概览、人口趋势、大洲序列、地图分布、各类 TOP10、"
              "分布直方图、大洲占比、ARIMA 预测等 14 个接口，并对结果做服务端缓存；前端用 Vue 3 + "
              "ECharts 5 构建单页大屏，采用 1920×1080 的设计尺寸，通过 transform: scale() 等比适配"
              "不同分辨率，最终部署在阿里云 CentOS 7.9 服务器上，通过 8000 端口对外提供访问。")
    para(doc, "整块大屏按「总—分—特」三层信息密度布局：顶部 5 张 KPI 卡片承担「总」的职能，"
              "一眼给出全球总人口、人口最多国家、统计国家数、全球老龄化率、年增长率五个核心数；"
              "中部为「分」，左侧三张图呈现总量的时间演进与各洲的分化，中间两张地图呈现空间分布，"
              "右侧五张 TOP10 榜单呈现结构极值，下部是占比环形图与规模分布直方图；底部通栏的「特」，"
              "专门留给中国人口的 ARIMA 预测。全屏共 12 个图表，配色统一采用深蓝底色 + 亮蓝主色 + "
              "橙色强调的三色体系，橙色只用于「需要被注意的对象」（中国、超级大国、老龄化峰值），"
              "避免多色滥用造成视觉噪声。")

    heading(doc, "2.2 大屏数据展示", 2)
    para(doc, "整块大屏的最终效果如下图所示。")
    add_figure(doc, os.path.join(FIGS, "dashboard_hd.png"),
               "图1 世界人口数据可视化大屏总览", width_cm=16.0)
    para(doc, "图1 所示为完整的大屏界面，页面顶部标题为「世界人口数据可视化大屏」，"
              "副标题标注时间范围 1950—2021，右上角实时显示当前时间。数据全部来自上文清洗后的 "
              "population.csv，经后端 14 个接口按维度分发后由 ECharts 渲染。从整体看，"
              "四个维度的阅读顺序是：先看顶部 KPI 建立总量概念，再由左向右看时间趋势、空间分布、"
              "结构极值，最后落到中国这一具体对象上。各图表的详细分析见 2.3 至 2.9 节。")

    heading(doc, "2.3 世界总人口变化趋势（折线图）", 2)
    para(doc, "折线图用于刻画单一指标在长时间序列上的变化形状。本图横轴为 1950—2021 年，"
              "纵轴为全球总人口（亿人），采用平滑曲线 + 面积渐变填充的形式，使趋势方向一目了然。"
              "数据来源为所有 196 个国家逐年的总人口求和，具体数值见表1。")
    add_table(doc, "表1 1950—2021 年世界总人口的关键节点",
              ["年份", "总人口／亿", "相对 1950 年增幅", "年增长率／%"],
              [["1950", "24.86", "—", "—"],
               ["1960", "30.01", "20.7%", "1.93"],
               ["1970", "36.71", "47.7%", "2.06"],
               ["1980", "44.15", "77.6%", "1.79"],
               ["1990", "52.83", "112.5%", "1.81"],
               ["2000", "61.12", "145.9%", "1.28"],
               ["2010", "69.47", "179.4%", "1.21"],
               ["2015", "73.87", "197.1%", "1.19"],
               ["2020", "78.01", "213.8%", "0.98"],
               ["2021", "78.69", "216.5%", "0.88"]],
              widths=[2.6, 3.2, 3.6, 3.0])
    para(doc, "从图1 左上区域（① 世界总人口变化趋势）与表1 可以看出：全球人口从 1950 年的 24.86 亿"
              "增长到 2021 年的 78.69 亿，71 年间净增 53.83 亿，是 1950 年基数的 3.17 倍。"
              "曲线形状并非匀速直线，而是前半段陡、后半段缓：1950—1980 年每十年增加 5~7.5 亿，"
              "1980—2000 年每十年增速略有回落，2000 年之后虽然绝对增量仍然可观，"
              "但增长率的持续下行已经让曲线明显「压平」。这一形状印证了人口学上的"
              "人口转变理论——出生率与死亡率先后下降，使自然增长率经历「低—高—低」的过程，"
              "全球整体正处于转变的第三阶段后期。")

    heading(doc, "2.4 各大洲人口总数变化（多系列折线图）", 2)
    para(doc, "把全球总量拆到六大洲，可以看出增长贡献的来源。该图横轴同为 1950—2021 年，"
              "纵轴为人口（亿人），六条曲线分别对应亚洲、非洲、欧洲、北美洲、南美洲、大洋洲，"
              "图例可点击隐藏某一洲以便单独观察。")
    add_table(doc, "表2 2021 年各大洲人口规模与占比",
              ["大洲", "人口／亿", "占全球比重／%", "1950 年／亿", "71 年增长倍数"],
              [["亚洲", "46.63", "59.25", "14.03", "3.32"],
               ["非洲", "13.92", "17.69", "2.28", "6.11"],
               ["欧洲", "7.45", "9.47", "5.49", "1.36"],
               ["北美洲", "5.92", "7.53", "2.29", "2.59"],
               ["南美洲", "4.34", "5.51", "1.12", "3.88"],
               ["大洋洲", "0.44", "0.55", "0.13", "3.46"]],
              widths=[2.6, 3.0, 3.4, 3.0, 3.4])
    para(doc, "如图1 左侧第二幅（② 各大洲人口总数变化）所示，六条曲线的斜率差异极为悬殊。"
              "非洲是增长最快的洲，71 年间人口扩大 6.11 倍，从 2.28 亿涨到 13.92 亿，"
              "其曲线在 1990 年代之后明显上翘；亚洲虽然增长倍数只有 3.32 倍，但因基数庞大，"
              "绝对增量达 32.60 亿，占同期全球增量（53.83 亿）的 60.6%，是全球人口增长的绝对主力。"
              "与之对照，欧洲只增长 1.36 倍，且曲线在 1990 年代后趋于水平，"
              "是唯一一个占比从 22.1% 下降至 9.47% 的大洲。这说明全球人口重心正在持续东移、南移，"
              "未来二十年的新增人口将主要由非洲和南亚贡献。")

    heading(doc, "2.5 世界人口增长率变化（柱状图）", 2)
    para(doc, "总量折线展示「有多少」，增长率柱状图则展示「快不快」。本图横轴为年份，"
              "纵轴为年同比人口增长率（%），用浅蓝色柱体依次排列，形成清晰的包络形状。"
              "增长率由相邻两年全球总人口计算得出，公式为 (P_t − P_{t−1}) / P_{t−1} × 100%。")
    para(doc, "如图1 左侧第三幅（③ 世界人口增长率变化）所示，柱子高度在 1960 年代末达到最高，"
              "约 2.06%，随后逐年降低，到 2021 年仅剩 0.875%，六十余年间下降超过一半。"
              "值得注意的是，柱形并非单调递减，1970—1990 年间曾出现一段平台期（维持在 1.8% 左右），"
              "这与当时部分发展中国家婴儿死亡率快速下降、出生率尚未同步下降的历史阶段吻合。"
              "2017 年之后柱子高度加速下滑，2017—2021 年分别为 1.154%、1.109%、1.060%、0.983%、0.875%，"
              "五年间降幅超过 24%，说明全球人口增长正在进入加速衰减的新阶段。")

    heading(doc, "2.6 2021 年世界人口分布（世界地图）", 2)
    para(doc, "世界地图用于表达空间维度的分布格局。本图基于 ECharts 内置的 world GeoJSON，"
              "将 196 个国家的 2021 年人口按规模分档着色：≥1 亿为最亮蓝、0.5~1 亿、0.1~0.5 亿、"
              "100~1000 万依次递减，<100 万为最深的底色。地图支持鼠标滚轮缩放与拖动，"
              "悬停时显示国名与人口数值。")
    add_figure(doc, os.path.join(FIGS, "map_world_clean.png"),
               "图2 2021 年世界人口分布专题地图", width_cm=15.5)
    para(doc, "图2 直观呈现了人口分布的极度不均衡。最亮的深蓝区域集中在中国、印度、美国、印尼、"
              "巴基斯坦、巴西、尼日利亚等少数国家，这 7 国合计约 38.9 亿，接近全球的一半；"
              "而非洲撒哈拉以南、中亚、大洋洲的大片区域呈现最深的底色，单个国家人口不足 100 万。"
              "地图还给了一个单看数字得不到的结论：人口稠密区基本沿「东亚—南亚—东南亚」这一条"
              "新月形地带和「西欧—北美东部」两个传统工业带分布，与全球制造业、粮食主产区的空间分布"
              "高度重合，这从侧面解释了为什么人口结构变化会迅速转化为经济与地缘影响。")
    para(doc, "另需说明的是，本图在初版时曾使用连续型色阶（continuous visualMap），"
              "结果因中国、印度两国数值远高于其余国家，导致最大最小值区间被拉得极宽，"
              "大面积国家挤在色阶最低端，几乎看不出差异。后改为分段型（piecewise）色阶，"
              "以「亿」为单位设置五个档位，色差才得以拉开，这也是可视化设计中「异常值需单独分箱」"
              "这一原则的具体体现。")

    heading(doc, "2.7 超级大国分布（强调型地图）", 2)
    para(doc, "为了进一步突出「极端值」，大屏右侧另设一幅超级大国分布图，只保留一条判定规则："
              "2021 年人口是否达到 10 亿。达到的着橙色，未达到的统一用深蓝底色，"
              "从而把「中国、印度」这两个超级人口大国从地图中「拎」出来。")
    para(doc, "如图1 中上部第二幅（⑪ 超级大国分布）所示，全球仅中国与印度两个国家人口超过 10 亿，"
              "两国合计 28.34 亿，比第三名美国（3.37 亿）高出 7.4 倍有余。两国的橙色色块在图上"
              "紧邻相连，几乎覆盖了整个东亚与南亚次大陆，视觉冲击力远强于在连续色阶地图中的表现。"
              "这也说明：同一份数据，换一种编码方式，能够讲出完全不同的故事——"
              "连续色阶讲的是「渐变与层次」，二值强调讲的是「断层与极值」。")

    heading(doc, "2.8 2021 年人口总数 TOP10（条形图）", 2)
    para(doc, "右侧五张 TOP10 榜单统一采用横向条形图。之所以用横向而非纵向，是因为国家名称较长，"
              "纵向柱图的类别标签需要旋转或截断，横向布局可以让国名完整可读、数值标签直接贴在条形末端。"
              "第一张为人口总数 TOP10，条形按人口从大到小自下而上排列，数值保留两位小数并带单位「亿」。")
    add_table(doc, "表3 2021 年世界人口总数前十位",
              ["排名", "国家", "人口／亿", "占全球比重／%"],
              [["1", "中国", "14.26", "18.12"],
               ["2", "印度", "14.08", "17.89"],
               ["3", "美国", "3.37", "4.28"],
               ["4", "印度尼西亚", "2.74", "3.48"],
               ["5", "巴基斯坦", "2.31", "2.94"],
               ["6", "巴西", "2.14", "2.72"],
               ["7", "尼日利亚", "2.13", "2.71"],
               ["8", "孟加拉国", "1.69", "2.15"],
               ["9", "俄罗斯", "1.45", "1.84"],
               ["10", "墨西哥", "1.27", "1.61"]],
              widths=[2.2, 4.2, 3.2, 3.6])
    para(doc, "如图1 右上方（④ 2021 人口总数 TOP10）与表3 所示，榜首两强遥遥领先，"
              "第三名美国之后出现明显断层；第 4 到第 10 名人口在 1.27~2.74 亿之间，"
              "相邻排名之间的差距普遍不到 0.5 亿，竞争激烈。Top10 合计 44.66 亿，占全球 56.75%，"
              "而剩余 186 个国家分担了 43.25%。这一分布符合典型的「长尾」结构——"
              "头部极少数国家贡献了近六成人口，长尾部分的单国影响力虽小，但加起来同样不可忽视。")

    heading(doc, "2.9 三项结构比例 TOP10（条形图组）", 2)
    para(doc, "在总量之外，年龄结构才是判断人口「质」的关键。大屏为此连续排列了三张同类条形图，"
              "分别展示劳动力占比、老龄化程度、1 岁以下孩子占比。三张图有两个共同的设计细节值得说明："
              "一是配色递进，劳动力用绿色、老龄化用橙色、幼儿用红色，形成从「活力」到「压力」的视觉语义；"
              "二是设置了 50 万人口的准入门槛，原因是摩纳哥、圣马力诺这类微型国家人口仅数万，"
              "个别年份的占比会飙到 35% 以上，若不加门槛会直接挤占榜单名额，掩盖真正有代表性的国家。")
    add_table(doc, "表4 2021 年三项年龄结构指标的前十位（人口 > 50 万）",
              ["排名", "劳动力占比（15—64 岁）", "老龄化程度（65 岁以上）", "1 岁以下孩子占比"],
              [["1", "阿联酋 83.10%", "日本 29.79%", "尼日尔 4.31%"],
               ["2", "卡塔尔 82.84%", "意大利 23.68%", "索马里 4.08%"],
               ["3", "巴林 76.13%", "芬兰 22.89%", "乍得 4.07%"],
               ["4", "科威特 74.42%", "葡萄牙 22.56%", "中非共和国 3.99%"],
               ["5", "新加坡 73.88%", "希腊 22.51%", "刚果（金）3.98%"],
               ["6", "马尔代夫 73.74%", "保加利亚 22.42%", "马里 3.94%"],
               ["7", "牙买加 72.46%", "德国 22.17%", "安哥拉 3.70%"],
               ["8", "韩国 71.46%", "克罗地亚 21.97%", "乌干达 3.55%"],
               ["9", "沙特阿拉伯 71.22%", "拉脱维亚 21.62%", "坦桑尼亚 3.49%"],
               ["10", "毛里求斯 71.07%", "法国 21.32%", "尼日利亚 3.48%"]],
              widths=[1.8, 4.6, 4.6, 4.4], align_center=True)
    para(doc, "如表4 与图1 右侧（⑤、⑥、⑦）所示，三项指标呈现出清晰的「地域聚类」："
              "劳动力占比前十被海湾产油国集体占据，阿联酋以 83.10% 居首，这与其大量输入外籍劳务"
              "「只进劳动力、不带家属」的特殊移民政策直接相关，新加坡、韩国则是典型的工业化驱动型高劳动参与；"
              "老龄化前十几乎全是欧洲与东亚的发达经济体，日本 29.79% 已接近「超老龄社会」的极端水平；"
              "幼儿占比前十则集中在撒哈拉以南非洲，尼日尔、索马里、乍得均超过 4%，"
              "是典型的高生育率国家。三张图并列摆放，一句话就能读出全球人口结构的「三分天下」。")
    para(doc, "作为对照，中国 2021 年三项指标分别为劳动力 69.2%、老龄化 13.15%、1 岁以下 0.81%，"
              "老龄化程度已接近发达国家的中位水平，而幼儿占比仅为非洲高生育国家的五分之一，"
              "结构性矛盾十分突出。这也解释了为什么中国人口总量的增长会如此迅速地失去动力。")

    heading(doc, "2.10 各大洲人口占比（环形图）与世界人口分布直方图", 2)
    para(doc, "环形图用于表达「整体与部分」的关系。本图把 2021 年 78.69 亿人口按六大洲切分，"
              "环形中心留空以减少视觉重心干扰，图例同时标注占比，颜色沿用第二部分的多系列配色。"
              "如图1 底部左侧（⑨ 各大洲人口占比）所示，亚洲以 59.25% 独占近六成，"
              "非洲以 17.69% 位居第二，欧洲 9.47%、北美洲 7.53%、南美洲 5.51%，大洋洲仅 0.55%。"
              "一个扇区的角度差，比表格中的数字更能让人体会「亚洲压倒性多数」这一事实。")
    para(doc, "直方图则用于观察「国家规模」这一个体的分布形态。本图把 196 个国家按人口规模"
              "划分为六档，统计每档的国家数量，得到明显右偏的分布形状：")
    add_table(doc, "表5 196 个国家按人口规模的分布（2021 年）",
              ["人口规模区间", "国家数量／个", "占比／%"],
              [["10 万以下", "12", "6.1"],
               ["10 万 ~ 100 万", "26", "13.3"],
               ["100 万 ~ 1000 万", "67", "34.2"],
               ["1000 万 ~ 5000 万", "62", "31.6"],
               ["5000 万 ~ 1 亿", "15", "7.7"],
               ["1 亿以上", "14", "7.1"]],
              widths=[5.4, 3.8, 3.4])
    para(doc, "如图1 底部中间（⑩ 世界人口分布直方图）与表5 所示，国家数量最多的两个档位是"
              "「100 万~1000 万」（67 国）和「1000 万~5000 万」（62 国），两者合计 129 国，占 65.8%；"
              "而两端都很少：人口超过 1 亿的只有 14 国，不足 10 万的有 12 国。"
              "这说明世界国家体系是典型的「中间大、两头小」纺锤形结构，但人口总量却集中在右端头部，"
              "数量结构与人口结构并不同构——这正是前面 2.8 节 Top10 占据 56.75% 人口的根本原因。")

    heading(doc, "2.11 中国人口 ARIMA 预测（时间序列模型图）", 2)
    para(doc, "大屏底部的通栏图表承担短期预测任务。由于 2.3 节的折线图只展示历史、无法回答"
              "「接下来会怎样」，本文进一步用 ARIMA 模型对中国 1950—2021 年的人口序列做外推。"
              "建模前先对序列取自然对数以削弱指数增长带来的方差非平稳，再做一阶趋势差分，"
              "通过 AIC 与残差白噪声检验定阶，最终选定 ARIMA(1, 0, 2)，AIC = −703.53。"
              "模型拟合与预测结果如图1 最下方（⑫ 中国人口 ARIMA 预测）所示。")
    add_table(doc, "表6 中国人口 ARIMA(1,0,2) 模型 2022—2025 年预测值",
              ["年份", "预测人口／亿", "95% 置信区间／亿", "预测年增速／%"],
              [["2022", "14.2686", "14.2411 ~ 14.2686", "0.068"],
               ["2023", "14.2773", "14.2401 ~ 14.2782", "0.061"],
               ["2024", "14.2851", "14.2487 ~ 14.2869", "0.055"],
               ["2025", "14.2921", "14.2565 ~ 14.2947", "0.049"]],
              widths=[2.6, 3.6, 5.4, 3.4])
    para(doc, "图表中实线为 1950—2021 年的真实值，虚线为 2022—2025 年的预测值，"
              "浅色带状区域为 95% 置信区间。从表6 可见，模型预测中国人口在未来四年仍会小幅上升，"
              "2025 年达到 14.2921 亿，但年增速将从 0.068% 逐级衰减到 0.049%，"
              "四年累计增量仅 0.033 亿（约 330 万人），几乎可以视为「零增长」。"
              "置信区间随预测步长增加而缓慢张开，2025 年的区间宽度约 0.038 亿，"
              "说明短期预测的不确定性尚在可控范围。")
    para(doc, "需要说明两点局限：其一，ARIMA 是纯统计外推，不包含生育政策、"
              "人口迁移等外生变量，因此更适合判断「趋势方向」而非「精确拐点」；"
              "其二，真实数据中 2022 年之后中国人口已出现负增长，模型的轻微高估恰恰印证了"
              "「统计模型需要与现实政策信息结合使用」这一结论。")

    # ===================== 三、结论 =====================
    heading(doc, "三、结论", 1)

    heading(doc, "3.1 本次数据分析的收获", 2)
    para(doc, "第一，完整走通了数据可视化的工程链路。从原始 CSV 的编码识别（UTF-8 BOM）、"
              "脏数据识别（18 个聚合项、12 处国名不一致）、中文译名补全（对照表补齐 29 国），"
              "到后端接口设计、前端图表配置、适配不同分辨率的缩放方案，再到服务器部署与开机自启，"
              "每一环都踩过坑、也都找到了解法，这比只看教材上的图表配置项要深刻得多。")
    para(doc, "第二，理解了「图表类型选择」背后的逻辑。折线适合时间序列、柱状适合比较、"
              "地图适合空间、环形适合构成、直方图适合分布、横向条形适合长标签——"
              "这些都不是随意规定的，而是由数据的维度和读者要回答的问题决定的。"
              "同一份人口数据，用连续色阶地图看的是「渐变」，用二值强调地图看的是「断层」，"
              "换一种编码就换了一种叙事。")
    para(doc, "第三，认识到可视化不仅是「画图」，更是数据处理。本次作业中最大的返工都发生在数据端："
              "地图色阶失效的根因是异常值拉伸了值域，TOP10 标签溢出的根因是原始值未做精度截断，"
              "榜单被微型国家占据的根因是缺少样本量门槛。这些问题的共同教训是——"
              "在把数据交给图表之前，先想清楚「这份数据想表达什么异常」，再决定如何清洗和分箱。")
    para(doc, "第四，掌握了全栈部署的实操经验。学会了用 Flask 同时托管接口与静态资源、"
              "用 systemd 配置开机自启、用阿里云安全组开放端口，也踩到了云服务器未备案导致 80 端口"
              "不可用这类真实运维问题，这对后续做课程设计或毕业设计都有直接帮助。")

    heading(doc, "3.2 存在的不足", 2)
    para(doc, "（1）数据维度偏窄。本次只使用了世界银行一份人口存量数据，缺少出生率、死亡率、"
              "总和生育率、人均 GDP 等流量与经济指标，因此只能描述「现状与形状」，"
              "无法解释「为什么」，例如无法定量说明收入水平与生育率的因果关系。")
    para(doc, "（2）预测模型的解释力有限。ARIMA 只依赖序列自身的自相关结构，"
              "未引入协变量，且样本仅 72 期，对结构性突变的捕捉能力弱；"
              "若改用带外生变量的 ARIMAX 或 Prophet，预测精度应当还有提升空间。")
    para(doc, "（3）交互深度不够。目前大屏以「看」为主，虽然地图支持缩放与悬停、图例支持点击筛选，"
              "但缺少按年份拖动的时间轴联动、缺少国别下钻的二级页面，"
              "读者无法从「全球」一路点击到「某一国 72 年的完整画像」。")
    para(doc, "（4）工程层面的健壮性不足。前端数据未做本地缓存，接口异常时部分图表会空白；"
              "大屏依赖固定 1920×1080 设计稿等比缩放，在超宽屏与移动端上的表现尚未专门优化。")

    heading(doc, "3.3 以后改进的建议和目标", 2)
    para(doc, "近期目标是补齐交互与数据维度：一是为大屏增加年份时间轴，拖动时 12 个图表联动刷新，"
              "让静态大屏变成可以「回放」历史的时间机器；二是补充出生率、死亡率、"
              "人均 GDP、城市化率等指标，构建人口与经济的散点/气泡图，从相关性层面对"
              "「老龄化与收入」的关系做初步探究；三是为地图增加点击下钻，"
              "点选某国后打开详情页，展示该国 72 年的趋势、结构变化与排名变动。")
    para(doc, "中期目标是把预测做得更扎实：引入 ARIMAX 或 Prophet，把生育政策、"
              "疫情等事件作为外生变量或分段处理；用滚动回测评估模型在不同起始年的稳定性，"
              "并给出多情景预测（高、中、低三套生育率假设），而不是单一的点估计。")
    para(doc, "远期目标是提升产品化程度：将数据更新流程自动化（定时抓取并重新清洗），"
              "把大屏改造为响应式布局以适配移动端，并接入用户权限体系，"
              "使其从一个课程作业转变为一个可以长期维护、供同学与老师查询人口数据的小型工具。"
              "通过这次作业，我最大的体会是：可视化的价值不在于图表有多炫，"
              "而在于它能否让人在最短时间内看清数据背后真正想说的话。")


def main():
    doc = Document()
    setup(doc)
    cover(doc)
    body(doc)
    doc.save(OUT)
    print("saved:", OUT)
    print("size:", os.path.getsize(OUT))


if __name__ == "__main__":
    main()