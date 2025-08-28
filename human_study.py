import os
import csv

import os
import re
import json
import pandas as pd
import matplotlib.pyplot as plt
from collections import defaultdict

def preprocess(input_dir, output_file):
    
    file_map = {
        "A.java":"original",
        "B.java":"egsi",
        "C.java":"codebuff",
        "D.java":"deepseek-r1-0528--free",
        "E.java":"gpt-4.1",
        "F.java":"claude-3.7-sonnet"
    }

    # 加载 name_map
    name_map_file = "./name_map.json"
    with open(name_map_file, "r", encoding="utf-8") as f:
        name_map = json.load(f)
        
    # 加载task_map
    with open("./code-materials/task_mapping.json", "r", encoding="utf-8") as f:
        task_map = json.load(f)

    # 匹配任务链接中的 task_id
    task_pattern = re.compile(r"task=(task\d+)")

    # 最终结果
    results = []

    # 遍历所有答卷文件
    for file in os.listdir(input_dir):
        if not file.endswith(".csv"):
            continue
        file_path = os.path.join(input_dir, file)

        # 先读 header
        with open(file_path, "r", encoding="utf-8") as f:
            header_line = f.readline().strip()
        headers = [h.strip('"') for h in header_line.split(",")]

        # 找到所有 task 入口点（“请选择与代码片段Target最相似”）
        task_blocks = []
        for idx, col in enumerate(headers):
            if "请选择与代码片段“Target”代码风格最相似的选项" in col:
                # 解析 task_id
                m = task_pattern.search(col)
                if m:
                    task_id = m.group(1)
                    task_blocks.append((task_id, idx))

        # 读数据（从第二行开始）
        df = pd.read_csv(file_path, skiprows=1, header=None)

        option_map = {1:"A", 2:"B", 3:"不确定"}
        for _, row in df.iterrows():
            for block_i, (task_id, pair_col) in enumerate(task_blocks):
                # 选项 (pair)
                choice = option_map[row[pair_col]]
                better_result = None if row[pair_col] == 3 else name_map[task_id]["1"][choice]
                better_result = file_map[better_result] if better_result in file_map else better_result

                # 每个 block 有固定的列偏移：pair + 格式5列 + 语法5列 + 语义5列
                base_col = pair_col

                format_scores, syntax_scores, semantic_scores = {}, {}, {}

                # 格式打分
                for j, opt in enumerate(["A","B","C","D","E"], start=1):
                    val = row[base_col + j]
                    if pd.notna(val):
                        key = file_map[name_map[task_id]["2"][opt]]
                        format_scores[key] = int(val)

                # 语法打分
                for j, opt in enumerate(["A","B","C","D","E"], start=6):
                    val = row[base_col + j]
                    if pd.notna(val):
                        key = file_map[name_map[task_id]["2"][opt]]
                        syntax_scores[key] = int(val)

                # 语义打分
                for j, opt in enumerate(["A","B","C","D","E"], start=11):
                    val = row[base_col + j]
                    if pd.notna(val):
                        key = file_map[name_map[task_id]["2"][opt]]
                        semantic_scores[key] = int(val)

                results.append({
                    "task_id": task_id,
                    "pair": task_map[task_id],
                    "Better Result": better_result,
                    "Format Similarity": json.dumps(format_scores, ensure_ascii=False),
                    "Syntactic Similarity": json.dumps(syntax_scores, ensure_ascii=False),
                    "Semantic Similarity": json.dumps(semantic_scores, ensure_ascii=False),
                })

    # 保存结果
    pd.DataFrame(results).to_csv(output_file, index=False, encoding="utf-8-sig")
    print(f"✅ 预处理完成，结果保存到 {output_file}")




def cal_success_rate(data_path):
    df = pd.read_csv(data_path)

    # 计算成功率
    col_name = "Better Result"
    egsi_count = (df[col_name] == "egsi").sum()
    orig_count = (df[col_name] == "original").sum()
    success_rate = egsi_count / (egsi_count + orig_count) * 100
    print(f"成功率: {success_rate:.2f}%")


def  similarity_distribution_bar(data_path, output_dir):
    df = pd.read_csv(data_path)
    # 定义方法和维度
    methods = ["gpt-4.1", "deepseek-r1-0528--free", "egsi", "claude-3.7-sonnet", "codebuff"]
    dimensions = {
        "Format Similarity": os.path.join(output_dir, "format_scores.png"),
        "Syntactic Similarity": os.path.join(output_dir, "syntax_scores.png"),
        "Semantic Similarity": os.path.join(output_dir, "semantic_scores.png")
    }

    # 统计并绘制
    for col, out_file in dimensions.items():
        scores_dict = {m: [] for m in methods}
        data = []
        for val in df[col]:
            scores = json.loads(val)
            data.append(scores)
        scores_dict = cal_score_distribution(data)
        print(scores_dict)

        # 转换为 DataFrame
        plot_df = pd.DataFrame(scores_dict)
        plot_df.reindex(methods)

        # 转换为 DataFrame
        plot_df = pd.DataFrame(scores_dict).T.sort_index()
        plot_df = plot_df[[1,2,3,4,5]]  # 确保顺序
        plot_df.plot(kind="barh", stacked=True, figsize=(10,6))

        plt.title(f"{col} Score %)")
        plt.xlabel("Amount")
        plt.ylabel("Transformation Method")
        plt.legend(title="分数")
        plt.tight_layout()
        plt.savefig(out_file, dpi=150)
        plt.close()

    print("✅ 统计完成，已输出三张图：format_scores.png, syntax_scores.png, semantic_scores.png")

def similarity_distribution_boxplot(data_path, output_dir):
    df = pd.read_csv(data_path)
    # 定义方法和维度
    methods = ["gpt-4.1", "deepseek-r1-0528--free", "egsi", "claude-3.7-sonnet", "codebuff"]
    dimensions = {
        "Format Similarity": os.path.join(output_dir, "format_scores.png"),
        "Syntactic Similarity": os.path.join(output_dir, "syntax_scores.png"),
        "Semantic Similarity": os.path.join(output_dir, "semantic_scores.png")
    }

    for col, out_file in dimensions.items():
        # 收集每个方法的分数
        scores_dict = {m: [] for m in methods}
        data = []
        for val in df[col]:
            scores = json.loads(val)
            data.append(scores)
        scores_dict = cal_score_distribution(data)
        print(scores_dict)

        # 转换为 DataFrame
        plot_df = pd.DataFrame(scores_dict)
        plot_df.reindex(methods)

        # 绘制箱线图
        plt.figure(figsize=(10,6))
        plot_df.boxplot(column=methods, grid=False)
        plt.title(f"{col} Score")
        plt.ylabel("Score")
        plt.xlabel("Transformation Method")
        plt.xticks(rotation=30)
        plt.tight_layout()
        plt.savefig(out_file, dpi=150)
        plt.close()

    print("✅ 绘制完成，已输出三张箱线图：format_boxplot.png, syntax_boxplot.png, semantic_boxplot.png")

def cal_score_distribution(data:list[dict]):
    methods_scores = defaultdict(lambda: defaultdict(int))  # method -> score -> count

    # 统计每个方法每个分值的出现次数
    for scores_dict in data:
        for method, score in scores_dict.items():
            methods_scores[method][score] += 1
                

    # 计算百分比
    percent_distribution = {}
    total = len(data)
    for method, score_counts in methods_scores.items():
        total = sum(score_counts.values())
        percent_distribution[method] = {score: round(count / total * 100, 2)
                                            for score, count in score_counts.items()}

    return percent_distribution

def to_dict(s):
    if isinstance(s, dict):
        return s
    try:
        return json.loads(s.replace("'", '"'))
    except:
        return {}
    
def similarity_distribution_bar_by_method_result(data_path, output_dir, classify_by_method):
    """
    按指定 classify_by_method 的 forsee_result 结果分类，
    在每个“分类”中，统计并绘制“所有 methods”的分数分布（1..5）。
    每个维度（Format/Syntactic/Semantic）会按分类各生成一张图。
    """
    os.makedirs(output_dir, exist_ok=True)
    df = pd.read_csv(data_path)

    # 需要统计的 methods（横轴条形的每一行）
    methods = ["gpt-4.1", "deepseek-r1-0528--free", "egsi", "claude-3.7-sonnet", "codebuff"]

    # 三个维度与输出文件名前缀
    dim_files = {
        "Format Similarity": "format",
        "Syntactic Similarity": "syntax",
        "Semantic Similarity": "semantic",
    }

    # 先确定分类集合（比如 Success / Failure-Modification / …）
    categories = set()
    for _, row in df.iterrows():
        categories.add(to_dict(row.get("forsee_result", {}))[classify_by_method])  
        

    # 对每个维度分别统计
    for col, prefix in dim_files.items():
        # 统计结构：dist[category][method][score] = percent
        dist = {}
        for cat in categories:
            dist[cat] = {}

        for _, row in df.iterrows():
            for method_name, cat in to_dict(row.get("forsee_result", {})).items():
                if method_name not in dist[cat]:
                    dist[cat][method_name] = []
                dist[cat][method_name].append(json.loads(row[col]))
                
            
        # 获取每个类别下的各method的分布分布
        for cat in dist:
            for method_name, scores in dist[cat].items():
                dist[cat][method_name] = cal_score_distribution(scores)[method_name]
        print(dist)

        # 为每个分类画一张图：行=methods，列=1..5分堆叠
        for cat, m2scores in dist.items():
            plot_df = pd.DataFrame({m: score_dict for m, score_dict in m2scores.items()}).T
            # 确保列顺序为 1..5（不存在的分数列补 0）
            for s in range(1, 6):
                if s not in plot_df.columns:
                    plot_df[s] = 0
            plot_df = plot_df[[1, 2, 3, 4, 5]]

            # 排序一下方法行，保持一致
            plot_df = plot_df.reindex(methods)

            ax = plot_df.plot(kind="barh", stacked=True, figsize=(10, 6))
            ax.set_title(f"{col} — Forsee Result: {cat}")
            ax.set_xlabel("Percent(%)")
            ax.set_ylabel("Transformation Method")
            ax.legend(title="Score", bbox_to_anchor=(1.02, 1), loc="upper left")
            plt.tight_layout()

            out_file = os.path.join(
                output_dir,
                f"{prefix}_scores_by_{cat}.png"
            )
            plt.savefig(out_file, dpi=150)
            plt.close()

    print(f"✅ 已按 {classify_by_method} 的 forsee_result 分组完成绘图；每个维度对每个分组各输出一张图。")

if __name__ == "__main__":
    data_path = "./results/processed_data.csv"
    if not os.path.exists(data_path):
        preprocess("./data", data_path)
    
    cal_success_rate(data_path)
    similarity_distribution_boxplot(data_path, "./results")
    
    methods = ["gpt-4.1", "deepseek-r1-0528--free", "egsi", "claude-3.7-sonnet", "codebuff"]
    similarity_distribution_bar_by_method_result(data_path, "./results", "egsi")
        