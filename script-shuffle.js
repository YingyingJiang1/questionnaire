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
const question = view === '1' ? 'Q1' : 'Q2-4';
document.getElementById('task-title').innerText =
  taskName.charAt(0).toUpperCase() + taskName.slice(1) + ": " + question;

const container = document.getElementById('code-container');

// 固定显示顺序
const viewNameOrder = {
  '1': ['Target', 'A', 'B'],
  '2': ['Target', 'A', 'B', 'C', 'D', 'E']
};

// 异步加载 name_map.json
async function loadNameMap() {
  const res = await fetch('name_map.json');
  if (!res.ok) throw new Error('Failed to load name_map.json');
  return await res.json();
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
async function initPanel(panelDiv, initialName, nameMapForView, nameOrder) {
  panelDiv.innerHTML = '';

  const btnGroup = document.createElement('div');
  btnGroup.className = 'file-buttons';

  nameOrder.forEach(name => {
    const file = nameMapForView[name];
    const btn = document.createElement('button');
    btn.innerText = name;
    btn.className = (name === initialName) ? 'active' : '';
    btn.addEventListener('click', async () => {
      editor.setValue(await loadFile(taskName, file), -1);
      Array.from(btnGroup.children).forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
    });
    btnGroup.appendChild(btn);
  });

  panelDiv.appendChild(btnGroup);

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
  editor.setValue(await loadFile(taskName, nameMapForView[initialName]), -1);

  return editor;
}

// 初始化页面
async function init() {
  const nameMap = await loadNameMap();
  if (!nameMap[taskName] || !nameMap[taskName][view]) {
    window.location.href = `404.html?msg=Invalid task or view`;
    return;
  }

  const nameMapForView = nameMap[taskName][view];
  const nameOrder = viewNameOrder[view];

  container.innerHTML = '';

  const leftPanel = document.createElement('div');
  leftPanel.className = 'code-panel';
  const rightPanel = document.createElement('div');
  rightPanel.className = 'code-panel';

  container.appendChild(leftPanel);
  container.appendChild(rightPanel);

  Split([leftPanel, rightPanel], { sizes: [50, 50], gutterSize: 8 });

  // 左边显示 Target
  await initPanel(leftPanel, 'Target', nameMapForView, nameOrder);
  // 右边显示第一个非 Target 名称
  const firstName = nameOrder.find(k => k !== 'Target');
  await initPanel(rightPanel, firstName, nameMapForView, nameOrder);
}

init();
