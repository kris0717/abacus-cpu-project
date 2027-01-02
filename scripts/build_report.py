#!/usr/bin/env python3
"""Build the course report, figures and presentation PDF from verified raw data."""
import json
import math
import re
from pathlib import Path
from xml.sax.saxutils import escape

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.font_manager import FontProperties
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, Image
from reportlab.pdfgen import canvas

ROOT = Path(__file__).resolve().parents[1]
FONT = "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf"
pdfmetrics.registerFont(TTFont("CJK", FONT))
pdfmetrics.registerFont(TTFont("Latin", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
plt.rcParams.update({"font.family": ["DejaVu Sans", FontProperties(fname=FONT).get_name()], "axes.unicode_minus": False, "font.size": 10, "svg.hashsalt": "abacus-cpu-project"})
BLUE = colors.HexColor("#17476b")
BODY = ParagraphStyle("Body", fontName="CJK", fontSize=10.2, leading=17, wordWrap="CJK", spaceAfter=9)
H1 = ParagraphStyle("H1", parent=BODY, fontSize=19, leading=27, textColor=BLUE, spaceAfter=17)
H2 = ParagraphStyle("H2", parent=BODY, fontSize=12.5, leading=19, textColor=BLUE, spaceAfter=10)
SMALL = ParagraphStyle("Small", parent=BODY, fontSize=8.2, leading=12)
CELL = ParagraphStyle("Cell", parent=SMALL, fontSize=8.0, leading=11)

def para(text, style=BODY):
    parts = re.split(r"([\x00-\x7f]+)", text)
    markup = "".join('<font name="Latin">'+escape(p)+'</font>' if p.isascii() else escape(p) for p in parts if p)
    return Paragraph(markup.replace("\n", "<br/>"), style)

def mixed_string(c, x, y, text, size):
    for p in re.split(r"([\x00-\x7f]+)", text):
        if not p: continue
        font = "Latin" if p.isascii() else "CJK"
        c.setFont(font, size); c.drawString(x,y,p)
        x += pdfmetrics.stringWidth(p,font,size)

def table(rows, widths):
    t = Table([[para(str(c), CELL) for c in row] for row in rows], colWidths=widths, repeatRows=1, hAlign="LEFT")
    t.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#e4edf4")), ("VALIGN", (0,0), (-1,-1), "TOP"), ("LINEBELOW", (0,0), (-1,0), .7, BLUE), ("LINEBELOW", (0,1), (-1,-1), .3, colors.HexColor("#d4dde4")), ("LEFTPADDING", (0,0), (-1,-1), 5), ("RIGHTPADDING", (0,0), (-1,-1), 5), ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6)]))
    return t

def footer(c, doc):
    c.setStrokeColor(colors.HexColor("#c5d5e0")); c.line(48, 39, A4[0]-48, 39)
    c.setFillColor(BLUE)
    mixed_string(c, 48, 26, "ABACUS CPU 平面波优化 | 课程项目报告 | 2027-01-02", 8)
    c.setFont("Latin",8)
    c.drawRightString(A4[0]-48, 26, str(doc.page))

def main():
    source = json.loads((ROOT/"data/final/summary.json").read_text())
    assert source["passed"] and len(source["results"]) == 9, "Only a complete passing matrix may generate the final report"
    rows = source["results"]
    assert all(r["valid"] for r in rows)
    meta = json.loads((ROOT/"submission.json").read_text())
    contribution_paragraphs = ['代码编写与调试、多数自动化测试以及日志和报告的整理都用到了 AI。算子输出按单线程与四线程逐元素比较，再由 SCF 原始日志检查收敛、总能量和配对加速比。详细记录见 CONTRIBUTION.md。']
    figures = ROOT/"figures"; figures.mkdir(exist_ok=True)
    output = ROOT/"output/pdf"; output.mkdir(parents=True, exist_ok=True)
    cases = ["Si2_80Ry_6k", "Si8_60Ry_4k", "Si8_gamma"]
    lookup = {(r["case"], r["omp"]): r for r in rows}
    fig, ax = plt.subplots(figsize=(8.2, 3.4))
    palette = ["#27648c", "#5696a4", "#cf8854"]
    for i, n in enumerate([1,2,4]):
        xs = [k+(i-1)*.23 for k in range(3)]
        vals = [lookup[c,n]["wall_speedup_median_paired"] for c in cases]
        bars = ax.bar(xs, vals, width=.22, color=palette[i], label=f"OMP={n}")
        ax.bar_label(bars, labels=[f"{v:.3f}x" for v in vals], fontsize=8, padding=3)
    ax.axhline(1, color="#555555", lw=1, linestyle="--")
    ax.set_xticks(range(3), cases); ax.set_ylim(.9, max(r["wall_speedup_median_paired"] for r in rows)+.13)
    ax.set_ylabel("端到端加速比（基线 / 候选）"); ax.legend(ncol=3, frameon=False, loc="upper left")
    ax.spines[["top","right"]].set_visible(False); fig.tight_layout()
    for ext in ["png","svg"]: fig.savefig(figures/f"speedup.{ext}", dpi=220, metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8.2, 3.3))
    labels = [f"{r['case']}\n{r['omp']}线程" for r in rows]
    predicted = []
    for r in rows:
        p = r["baseline_veff_pw_median_s"] / r["baseline_wall_median_s"]
        s = r["veff_pw_speedup_median_paired"]
        predicted.append(1/((1-p)+p/s))
    ax.plot(range(9), predicted, "o-", label="仅 Veff 改善的 Amdahl 估计", color=palette[0])
    ax.plot(range(9), [r["wall_speedup_median_paired"] for r in rows], "s-", label="端到端实测", color=palette[2])
    ax.set_xticks(range(9), labels, fontsize=6.5); ax.set_ylabel("加速比"); ax.legend(frameon=False, fontsize=8)
    ax.spines[["top","right"]].set_visible(False); fig.tight_layout()
    for ext in ["png","svg"]: fig.savefig(figures/f"amdahl.{ext}", dpi=220, metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(8.2, 2.5)); ax.axis("off")
    nodes = ["G 空间波函数", "Z 逆 FFT", "散射到实空间", "XY 逆 FFT", "乘有效势", "XY 正 FFT", "收集 Z 棒", "Z 正 FFT 并累加"]
    for i, label in enumerate(nodes):
        row = i//4; col = i%4 if row==0 else 3-i%4
        x=.02+col*.25; y=.65 if row==0 else .12
        ax.text(x+.105,y+.08,label,ha="center",va="center",fontsize=9, bbox=dict(boxstyle="round,pad=.7",facecolor="#e4edf4",edgecolor="#27648c"))
        if i<7:
            j=i+1; r2=j//4; c2=j%4 if r2==0 else 3-j%4
            nx=.02+c2*.25; ny=.65 if r2==0 else .12
            start=(x+.225,y+.08) if row==0 and r2==row else (x-.015,y+.08) if r2==row else (x+.105,y-.06)
            end=(nx-.015,ny+.08) if row==0 and r2==row else (nx+.225,ny+.08) if r2==row else (nx+.105,ny+.22)
            ax.annotate("",xy=end,xytext=start,arrowprops=dict(arrowstyle="->",color="#27648c"))
    fig.tight_layout()
    for ext in ["png","svg"]: fig.savefig(figures/f"dataflow.{ext}", dpi=220, metadata={"Date": None} if ext == "svg" else None)
    plt.close(fig)

    for svg in figures.glob("*.svg"):
        svg.write_text("\n".join(line.rstrip() for line in svg.read_text().splitlines()) + "\n")

    speeds = [r["wall_speedup_median_paired"] for r in rows]
    errors = [r["abs_delta_energy_eV"] for r in rows]
    best = max(rows, key=lambda r:r["wall_speedup_median_paired"])
    summary = f"9 组配置均通过 SCF 收敛与能量一致性检查，端到端加速比为 {min(speeds):.3f}x 至 {max(speeds):.3f}x；最大能量差 {max(errors):.2e} eV，低于 1e-8 eV 阈值。最佳配置为 {best['case']}、{best['omp']} 线程。"
    sections = [
      ("一、背景与选题", [
        "ABACUS 是用于电子结构计算的开源密度泛函理论软件。平面波自洽场（SCF）计算反复执行 Hamiltonian 对波函数的作用，其中有效局域势涉及 G 空间与实空间之间的 FFT，非局域赝势涉及投影子收缩。本项目针对笔记本 CPU 上这些重复计算的线程调度、内存拷贝和循环访问开销。",
        "选择该题的原因是工作负载真实、上游源码和官方测试公开、输入可以固定，而且优化可以在不修改物理模型及 INPUT 语义的前提下验证。基线固定为上游 0d35f6fff61d5c13b21d23eba6e627c5cfffbc7a。本项目使用实际构建、测试与原始日志作为验证依据。",
        "基础版范围：完成基线/候选构建、官方内核测试、非局域循环局部性优化和统一测法。进阶版范围：加入 CPU 能带级 OpenMP 并行、消除冗余拷贝、修复嵌套 FFTW 线程开销，并对小能带组保留网格并行路径。GPU、量化、混合精度和新的物理算法不在本项目范围内。",
        "项目使用三个固定硅算例测量本机性能，并用官方 GTest 验证正确性。九组数据比较基线 0d35f6f 与候选 1376140，均在上游审查修订前取得。"
      ]),
      ("二、方法与系统结构", [
        "基线对能带逐个执行逆 FFT、有效势乘法和正 FFT；FFT 内部按网格平面并行。候选在使用原生 FFTW 的 OpenMP CPU 上，满足每个 pool 仅一个 rank、关闭 gamma_only、标量波函数且每线程至少四个能带时，把能带分配给外层 OpenMP 线程。每线程独立使用 fftw_malloc 分配的实/倒空间缓冲区，以保持 FFTW 新数组执行所要求的对齐。",
        "能带并行期间，FFT 的内部 OpenMP 网格循环按串行分支执行，减少重复同步。Y 方向计划本来就在 x 平面循环中执行，因此用单线程创建，并恢复原 planner 线程设置；x/z 计划保留原设置。KML、MKL、Sunway 后端保留原能带执行路径。较小能带组回到网格并行，避免静态分配的不均衡。",
        "第二类优化将共线/非共线非局域收缩按（原子、投影子）并行，缓存跨步 deeq 系数并在寄存器中累加，连续写回能带结果。第三类优化预计算每个平面波的 |G+k|、预建 beta 与 ih 映射，合并结构因子循环，并用准确的相位分支处理 (-i)^l。第四类优化把 1/nxyz 外提到循环外。",
        "单线程及回退路径直接使用 FFT 内部实空间缓冲区，消除每能带两次完整复数网格拷贝。公共算子接口和用户 INPUT 参数保持原语义；并行浮点累加可能改变末位数值，使用能量容差和算子逐元素对比验证。"
      ]),
      ("三、实验设置", [
        "硬件：Intel Core i5-10200H @ 2.40 GHz，4 个物理核、8 个逻辑 CPU，15 GiB 可见内存；实验不使用加速卡。系统：Ubuntu 26.04.1 LTS。编译器：GCC/G++ 15.2.0；CMake 4.5.1；Release 使用 -O3 -DNDEBUG，启用 OpenMP/MPI，关闭 LCAO/ELPA/native 优化。",
        "数学库：FFTW 3.3.10（OpenMP 后端）、OpenBLAS 0.3.34、LibXC 7.2.2、MPI/MPICH 4.3.2。两份可执行文件使用相同编译和库设置；候选开启 BUILD_TESTING，基线关闭该选项，这只控制测试目标，不改变运行代码优化参数。完整构建设置和 ldd 记录见 verification/。",
        "算例：Si2 原胞，80 Ry，6x6x6 k 网格；Si8 常规胞，60 Ry，4x4x4 k 网格；Si8_gamma，60 Ry，单 Gamma 点，使用复数 PW FFT。新脚本将该算例命名为 Si8_single_kpt。共同设置：双精度 CPU、dav_subspace、scf_thr=1e-7、scf_nmax=100。晶格常数为 10.2 bohr。所有 INPUT、STRU、KPT 和输出日志逐次保存。",
        "赝势来自固定上游提交中的 tests/PP_ORB/Si.pz-vbc.UPF；其元数据标明 Von Barth-Car、PZ、NC、4 个价电子。源文件 SHA-256 写入环境记录。仓库根 LICENSE 为 LGPL-3.0，但该赝势没有单独许可证声明，不对独立许可作推断；资料仓库保存来源和哈希，通过上游取用该文件。",
        "测法：每组配置先分别预热基线和候选一次，再交替运行三对；一个 MPI rank，OMP=1/2/4。taskset 绑定到不同物理核，OMP_PROC_BIND=close、OMP_PLACES=cores、OPENBLAS_NUM_THREADS=1。端到端延迟由 Python monotonic 包围完整启动与结束，因此包含 MPI/进程启动；Veff 时间来自 ABACUS Operator:veff_pw timer。",
        "加速比定义为每对基线/候选时间比的中位数；时间列分别为三次时间中位数。能量差取六次实测能量的 max-min，阈值为 1e-8 eV。必须同时满足退出码 0、明确 SCF 收敛、能量与计时存在。刻意设置 scf_nmax=1 的负向用例返回 1，证明未收敛结果不能被报告为成功。"
      ]),
      ("四、结果与分析", [summary,
        "表中列出全部九组预先设定配置，没有剔除慢结果或选取最快单次。图表使用同一份 summary.json 生成。三次重复只能反映本机这次实验的波动，未提供统计显著性或跨设备泛化结论。",
        "另用 ABACUS 3.10.1 补测固定 Si2 原胞，截断能从 40 Ry 逐步增加到 100 Ry。七次均在第 5 步收敛。80 Ry 与 100 Ry 的总能量差折合 0.002424 meV/原子，详细数据见 data/Si2-cutoff/runs/cutoff.csv。"
      ]),
      ("五、结论、不足与下一步", [
        summary,
        "基础版和进阶版的代码、正确性验证、复现脚本及原始日志已完成；报告与资料随仓库提供。性能增益主要来自减少同步、拷贝和重复计算，而非改变物理模型。小能带组的回退条件解决了 Si2 在 4 线程下的负载不均衡问题。",
        "Amdahl 模型使用基线 Veff 占端到端时间比例 p，及该计时器加速比 Sv，给出 1/[(1-p)+p/Sv]。实际端到端收益还包含非局域等其他内核改善和进程启动噪声，因此该图用于对照局部优化对整体收益的限制，而非因果归因。",
        "能带负载均衡上界为 nbands/[T*ceil(nbands/T)]。Si2 的 14 能带分到 4 线程是 4/4/3/3，上界为 0.875；每线程至少四能带的门槛使该配置走回退路径。固定门槛仍是经验性的，尚未在更大系统和更多线程数上验证。",
        "Roofline 方面，两个复数网格拷贝每能带约产生 64*nrxx 字节读写流量，消除拷贝可以减少内存带宽压力。FFT 的同步和调度成本不由传统 FLOP/Byte 比例充分表达。本次未测峰值带宽、硬件计数器、CPI 或实际 FLOP/s，不绘制带虚构坐标的 Roofline 图。",
        "上游 PR #8697 经两位维护者批准，于 2027-01-01 合入 develop（5618aec）。修订版限制了能带并行区内的 FFTW 嵌套线程，并补充了单精度缓冲区测试。双精度测试 6/6 通过，启用单精度后共 12/12 通过。上游合并版未重跑完整性能矩阵。原实验仅覆盖一台 CPU，每组实测三次，wall time 包含启动开销。后续可在不同核数上复测并增加重复次数。"
      ]),
      ("六、AI 使用说明与验证", [
        *contribution_paragraphs,
        "新增算子回归测试覆盖两种 FFT 顺序、两个 k 点、4/16/17 能带，以及单线程/四线程对比，共 6 个用例。仅将并行路径势能乘法减半时，4 个并行用例失败、2 个回退用例通过；恢复后 6 个通过，证明测试覆盖新增路径。",
        "官方测试：Hamilt kernels 17/17、PW kernels 3/3、basis_pw_k_serial 7/7（另 1 项手动 timer 基准跳过）、op_pw_meta 1/1，均在 OMP=1/2/4 下通过；新增 Veff 测试 6/6。MPI PW 测试在 MPI=1、OMP=2 下 52/52（1 skipped），MPI=2、OMP=1 下 53/53。准确命令和证据见 REVIEW.md 与 verification/。",
        "规范、实现及测法的核查记录见 REVIEW.md；原始输入与日志见 data/final/。治理检查无 ERROR，包含需说明的头文件依赖和文档提示。审查修订后的测试见 MAINTAINER_REVIEW.md，合并与检查结果见 MERGE_REVIEW.md。"
      ])
    ]

    story = [Spacer(1,55), para("ABACUS CPU 平面波 Hamiltonian 优化", H1), para("课程项目报告", H2), Spacer(1,20), para(summary), Spacer(1,20)]
    for label, key in [("上游原始仓库", "upstream"),("核心仓库", "core"),("资料仓库", "materials"),("向上游 PR", "pull_request")]:
        story += [para(label,H2), para(meta.get(key) or "无",SMALL)]
    story += [Spacer(1,15), para("初稿日期：2026-12-28\n基线：0d35f6f\n候选："+meta["core_commit"][:12],SMALL), para("PR #8697 于 2027-01-01 合并至 develop（5618aec）。九组性能数据来自审查修订前的候选版本。",SMALL)]
    md = ["# ABACUS CPU 平面波 Hamiltonian 优化", "", "课程项目报告，2026-12-28 初稿，2027-01-02 更新合并记录", "", summary, ""]
    md += [f"- {key}: {meta.get(key) or '无'}" for key in ["upstream","core","materials","pull_request","core_commit"]]
    md.append(f"- 上游合并：[`{meta['merge_commit'][:7]}`]({meta['merge_url']}) · [合并与审查记录](MERGE_REVIEW.md)")
    result_table = [["算例", "OMP", "基线(s)", "候选(s)", "wall加速", "Veff加速", "能量差(eV)"]]
    for r in rows: result_table.append([r["case"],r["omp"],f"{r['baseline_wall_median_s']:.3f}",f"{r['candidate_wall_median_s']:.3f}",f"{r['wall_speedup_median_paired']:.3f}x",f"{r['veff_pw_speedup_median_paired']:.3f}x",f"{r['abs_delta_energy_eV']:.2e}"])
    for i,(title, paragraphs) in enumerate(sections):
        story += [PageBreak(),para(title,H1)]
        md += ["", "## "+title, ""]
        if i==3:
            story += [table(result_table,[113,25,61,61,58,58,70]),Spacer(1,9),Image(str(figures/"speedup.png"),width=498,height=206)]
            md += ["| "+" | ".join(map(str,r))+" |" for r in result_table[:1]]+["|---|---:|---:|---:|---:|---:|---:|"]+["| "+" | ".join(map(str,r))+" |" for r in result_table[1:]]+["", "![端到端加速比](figures/speedup.png)", ""]
        for p in paragraphs: story.append(para(p)); md += [p,""]
        if i==1:
            story.append(Image(str(figures/"dataflow.png"),width=498,height=151)); md += ["![系统数据流](figures/dataflow.png)",""]
        if i==4:
            story.append(Image(str(figures/"amdahl.png"),width=498,height=200)); md += ["![Amdahl 模型对照](figures/amdahl.png)",""]
    doc = SimpleDocTemplate(str(output/"abacus_cpu_project_report.pdf"),pagesize=A4,rightMargin=48,leftMargin=48,topMargin=48,bottomMargin=51,title="ABACUS CPU 平面波优化课程项目报告",author="项目提交者（AI 辅助，详见使用说明）")
    doc.build(story,onFirstPage=footer,onLaterPages=footer)
    (ROOT/"report.md").write_text("\n".join(md),encoding="utf-8")

    # A portable presentation PDF plus editable outline, generated from the same verified data.
    deck = canvas.Canvas(str(output/"abacus_cpu_presentation.pdf"),pagesize=(960,540))
    slide_items = [("ABACUS CPU 平面波优化",summary,None), ("真实 SCF 负载与优化范围",sections[0][1][0],None), ("能带并行与 FFT 数据流",sections[1][1][0],"dataflow.png"), ("九组配置的完整结果",summary,"speedup.png"), ("局部优化受 Amdahl 与负载均衡限制",sections[4][1][2],"amdahl.png"), ("验证、AI使用与个人贡献", "代码实现、问题定位及多数自动化验证由 AI 辅助完成。本人承担任务定义、候选方案提供、验证要求、项目推进和材料审查。完整分工见 CONTRIBUTION.md；准确测试输出与原始数据随仓库提供。",None)]
    outline=["# 演示材料源稿", "", "PDF 版本：output/pdf/abacus_cpu_presentation.pdf", ""]
    for idx,(title,text,chart) in enumerate(slide_items):
        deck.setFillColor(colors.HexColor("#f5f8fa")); deck.rect(0,0,960,540,fill=1,stroke=0)
        deck.setFillColor(BLUE); mixed_string(deck,42,473,title,28)
        p=para(text,ParagraphStyle("SlideBody",parent=BODY,fontSize=16,leading=25))
        w,h=p.wrap(865,170); p.drawOn(deck,42,425-h)
        if chart: deck.drawImage(str(figures/chart),70,68,width=820,height=260,preserveAspectRatio=True,anchor="c")
        elif idx==5:
            p=para("核心仓库："+meta["core"]+"\n资料仓库："+meta["materials"]+"\nPR："+(meta.get("pull_request") or "无")+"\n原始输入与日志、复现脚本、测试与审查记录均随资料仓库提供。",ParagraphStyle("SlideLinks",parent=BODY,fontSize=14,leading=25))
            w,h=p.wrap(865,170); p.drawOn(deck,42,210-h)
        deck.setFillColor(BLUE); mixed_string(deck,42,23,"测量版本 0d35f6f 与 1376140 | PR #8697 已于 2027-01-01 合入 develop（5618aec）",9)
        deck.setFont("Latin",9)
        deck.drawRightString(918,23,str(idx+1)); deck.showPage()
        outline += ["## "+title,"",text,""]
        if chart: outline += [f"![图表](figures/{chart})",""]
    deck.save(); (ROOT/"presentation.md").write_text("\n".join(outline),encoding="utf-8")
    print("Generated report PDF, presentation PDF, editable sources and charts")

if __name__ == "__main__": main()
