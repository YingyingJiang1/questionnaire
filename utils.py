import os
import shutil
import json
    
import re
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse
import math
import random
from typing import List, Dict
import csv
import pandas as pd


def modify_code_structure():

    # 原始目录
    root_dir = "code-materials"
    # 合并后的目录前缀
    task_prefix = "task"

    # 期望的文件名集合
    required_files = {"Target.java", "A.java", "B.java", "C.java", "D.java", "E.java", "F.java"}

    # 收集符合条件的最深层目录
    valid_dirs = []

    for dirpath, dirnames, filenames in os.walk(root_dir):
        filenames_set = set(filenames)
        if required_files.issubset(filenames_set):
            valid_dirs.append(dirpath)

    # 映射字典
    task_mapping = {}

    # 每个符合条件的目录对应一个 taskN
    for i, d in enumerate(valid_dirs):
        task_name = f"{task_prefix}{i+1}"
        task_path = os.path.join(root_dir, task_name)
        os.makedirs(task_path, exist_ok=True)

        # 保存映射
        task_mapping[task_name] = d.replace(root_dir, "")

        for file in required_files:
            src_file = os.path.join(d, file)
            dst_file = os.path.join(task_path, file)
            shutil.copy2(src_file, dst_file)

    # 导出映射文件
    mapping_file = os.path.join(root_dir, "task_mapping.json")
    with open(mapping_file, "w", encoding="utf-8") as f:
        json.dump(task_mapping, f, indent=4, ensure_ascii=False)

    print(f"转换完成！仅处理包含完整 Target + A-F 的目录。映射已保存到 {mapping_file}")
    


user_preference = """
您的编程经验[单选题]
初级（＜1年）
中级（1-3年）
高级（＞ 3年）

您比较关注哪方面的代码风格？[多选题]
格式/Formatting（缩进，空格，换行等）
语句和结构 / Code Structure（控制流语句和表达式的习惯，语言特性等）
注释/Comments （是否存在、是否清晰，一致性等）
命名/Naming （变量、函数、类名命名是否有意义、一致）
代码重复 / Code Duplication（是否避免重复代码）
函数设计（长度，单一职责等）
其他____
"""

def generate_questionnaire(questionnaire_id, task_ids: list[int], template_path: str, output_path: str):
    """
    根据模板生成包含多个任务的问题组，每个任务的 task 参数自动替换。
    先匹配 URL 链接，再修改链接里的 task 参数，每个任务之间添加分页符。
    """
    # 读取模板
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    # 匹配 URL 链接的正则
    url_pattern = re.compile(r"https?://[^\s\]\)]+")  # 匹配 http:// 或 https:// 直到空格或 ] ) 结束

    result = []
    for id in task_ids:
        task_name = f"task{id}"

        def replace_url(match):
            url = match.group(0)
            # 解析 URL
            parsed = urlparse(url)
            query = parse_qs(parsed.query)
            # 替换 task 参数
            query['task'] = [task_name]
            # 生成新的 query
            new_query = urlencode(query, doseq=True)
            # 重组 URL
            new_url = urlunparse(parsed._replace(query=new_query))
            return new_url

        # 替换模板中所有 URL 的 task 参数
        task_text = url_pattern.sub(replace_url, template)
        task_text = f"**Task{id}**[段落说明]\n\n" + task_text
        result.append(task_text)

        # 不是最后一个任务才加分页
        if id != task_ids[-1]:
            result.append("\n\n===分页===\n\n")

    output_text = "".join(result)

    # 写入输出文件
    with open(output_path, "w", encoding="utf-8") as f:
        f.write(f"代码风格相似度调查{questionnaire_id}\n\n")
        f.write("问卷共有5页，一共18道问题\n")
        f.write(user_preference)
        f.write("\n\n===分页===\n\n")
        f.write(output_text)

    print(f"✅ 已生成 {len(task_ids)} 个任务到 {output_path}")
    

def add_forsee_result(processed_data_path, forsee_result_path):
    df = pd.read_csv(processed_data_path)

    # 读取 forsee_result.json
    with open(forsee_result_path, "r", encoding="utf-8") as f:
        forsee_result = json.load(f)

    # 为每一行匹配 forsee_result
    def get_forsee_result(task_id):
        return forsee_result.get(task_id, {})  # 如果没有，返回空字典
    
    df["forsee_result"] = df["task_id"].apply(get_forsee_result)

    # 保存到新 csv
    df.to_csv(processed_data_path, index=False, encoding="utf-8")

    print("处理完成，结果已保存到", processed_data_path)


def split_tasks(n: int, m: int) -> dict[int, list[int]]:
    tasks = list(range(1, n + 1))  # 顺序任务
    k = math.ceil(n / m)  # 问卷数量
    result = {i: [] for i in range(1, k + 1)}

    start = 0
    for i in range(1, k + 1):
        end = min(start + m, n)
        result[i] = tasks[start:end]
        start = end

    return result

def generate_all_questionnaires(n: int, m: int, template_path: str, output_dir: str = "./questionnaires", mapping_file: str = "mapping.csv"):
    """
    生成 m 份问卷，并保存映射关系（合并形式）
    """
    os.makedirs(output_dir, exist_ok=True)

    # 任务分配
    assignments = split_tasks(n, m)

    # 逐份问卷生成
    for qid, task_ids in assignments.items():
        filename = os.path.join(output_dir, f"代码风格相似度调查{qid}.txt")
        generate_questionnaire(qid, task_ids, template_path, filename)

    # 保存合并后的映射关系 CSV
    mapping_path = os.path.join(output_dir, mapping_file)
    with open(mapping_path, "w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["问卷编号", "任务IDs"])
        for qid, task_ids in assignments.items():
            tids_str = ",".join(map(str, sorted(task_ids)))
            writer.writerow([qid, tids_str])

    print(f"✅ 已生成 {len(assignments)} 份问卷到 {output_dir}，任务映射已保存到 {mapping_path}")
    return assignments

# 示例
if __name__ == "__main__":
    modify_code_structure()
    add_forsee_result("results/processed_data.csv", "results/forsee_result.json")
    
    # n = 48  # 任务数
    # m = 4   # 问卷份数
    # template_path = "template.txt"  # 你的问卷模板
    # generate_all_questionnaires(n, m, template_path)


