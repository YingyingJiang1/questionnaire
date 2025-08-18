function getQueryParam(name) {
  const urlParams = new URLSearchParams(window.location.search);
  return urlParams.get(name);
}

// 从 URL 获取参数
const taskName = getQueryParam('task');
const view = getQueryParam('view');

// 正确的 URL 格式
const correctFormat = "?task=taskX&view=Y";

// 如果参数错误，跳转到 404
if (!taskName || !view || !['1', '2'].includes(view)) {
  window.location.href = `404.html?msg=Invalid URL. Correct format: ${correctFormat}`;
}

// 修改标题显示：首字母大写 + Q + view
question = view == '1' ? 'Q1' : 'Q2-4';
document.getElementById('task-title').innerText =
  taskName.toString()[0].toUpperCase() + taskName.toString().slice(1) + ": " + question;

const filesViewMap = {
  '1': ['Target.java', 'A.java', 'B.java'],
  '2': ['Target.java', 'B.java', 'C.java', 'D.java', 'E.java', 'F.java']
};

// 文件名映射表
const nameMap = {
  '1': {
    'Target.java': 'Target',
    'A.java': 'A',
    'B.java': 'B'
  },
  '2': {
    'Target.java': 'Target',
    'B.java': 'A',
    'C.java': 'B',
    'D.java': 'C',
    'E.java': 'D',
    'F.java': 'E'
  }
};

const files = filesViewMap[view];
const container = document.getElementById('code-container');

// 文件名映射函数
function mapFileName(filename, view) {
  return nameMap[view]?.[filename] || filename.replace('.java', '');
}

async function loadFile(task, filename) {
  try {
    const res = await fetch(`code-materials/${task}/${filename}`);
    if (!res.ok) return `Error loading ${filename}`;
    return await res.text();
  } catch (e) {
    return `Error loading ${filename}`;
  }
}

async function init() {
  container.innerHTML = '';
  const contents = await Promise.all(files.map(f => loadFile(taskName, f)));

  contents.forEach((code, index) => {
    const panel = document.createElement('div');
    panel.className = 'code-panel';

    const header = document.createElement('div');
    header.className = 'code-header';
    if (files[index].startsWith('Target')) header.classList.add('target');
    header.innerText = mapFileName(files[index], view); // ✅ 使用映射后的名字
    panel.appendChild(header);

    const editorDiv = document.createElement('div');
    editorDiv.className = 'code-editor';
    panel.appendChild(editorDiv);

    container.appendChild(panel);

    // 初始化 Ace Editor
    const editor = ace.edit(editorDiv);
    editor.setTheme("ace/theme/monokai");
    editor.session.setMode("ace/mode/java");
    editor.setValue(code, -1);
    editor.setOptions({
      readOnly: true,
      highlightActiveLine: false,
      highlightGutterLine: false,
      showPrintMargin: false,
      showInvisibles: true,
      useWorker: false,
      fontSize: "14pt",
    });
  });

  // 初始化 Split.js，可拖动宽度
  Split(Array.from(container.children), { sizes: Array(files.length).fill(100/files.length), gutterSize: 8 });
}

init();
