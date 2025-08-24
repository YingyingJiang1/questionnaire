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
const question = view == '1' ? 'Q1' : 'Q2-4';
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

// 初始化每个屏幕
async function initPanel(panelDiv, initialFile) {
  panelDiv.innerHTML = '';

  // 按钮组
  const btnGroup = document.createElement('div');
  btnGroup.className = 'file-buttons';

  files.forEach(file => {
    const btn = document.createElement('button');
    btn.innerText = mapFileName(file, view);
    btn.className = (file === initialFile) ? 'active' : '';
    btn.addEventListener('click', async () => {
      // 切换代码
      editor.setValue(await loadFile(taskName, file), -1);
      // 更新按钮样式
      Array.from(btnGroup.children).forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
    });
    btnGroup.appendChild(btn);
  });

  panelDiv.appendChild(btnGroup);

  // 代码编辑器
  const editorDiv = document.createElement('div');
  editorDiv.className = 'code-editor';
  panelDiv.appendChild(editorDiv);

  const editor = ace.edit(editorDiv);
  editor.setTheme("ace/theme/monokai");
  editor.session.setMode("ace/mode/java");
  editor.setOptions({
    readOnly: true,
    highlightActiveLine: false,
    highlightGutterLine: false,
    showPrintMargin: false,
    showInvisibles: true,
    useWorker: false,
    fontSize: "14pt",
  });

  // 加载初始文件
  editor.setValue(await loadFile(taskName, initialFile), -1);

  return editor;
}

async function init() {
  container.innerHTML = '';

  // 创建左右两屏
  const leftPanel = document.createElement('div');
  leftPanel.className = 'code-panel';
  const rightPanel = document.createElement('div');
  rightPanel.className = 'code-panel';

  container.appendChild(leftPanel);
  container.appendChild(rightPanel);

  // 初始化 Split.js 可拖动
  Split([leftPanel, rightPanel], { sizes: [50, 50], gutterSize: 8 });

  // 初始化两个面板
  // 左边显示 Target.java
  await initPanel(leftPanel, 'Target.java');
  // 右边显示 A.java
  await initPanel(rightPanel, 'A.java');
}

init();
