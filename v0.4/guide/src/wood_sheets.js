import css from './wood_sheets.css';

const sheets = [
  { title: '切割图', sub: '01 · 排料和刀序', url: './DD01-wood-integer-layout.png' },
  { title: '打磨图', sub: '02 · 锯缝和修边', url: './DD01-wood-integer-sanding.png' }
];
const pdf = './DD01-wood-integer-A4.pdf';

// Keep the drawings above the glue panel without disturbing step or camera state.
export function setupWoodSheets() {
  const $ = id => document.getElementById(id);
  const style = document.createElement('style');
  style.textContent = css;
  document.head.append(style);
  const tiles = sheets.map(({title, sub, url}) => `
    <div class="sheet-tile">
      <a class="sheet-view" href="${url}" target="_blank" rel="noopener">
        <img loading="lazy" src="${url}" width="1365" height="1930" alt="">
        <span>查看${title}<small>${sub}</small></span>
      </a>
      <a href="${url}" download>下载${title} PNG</a>
    </div>`).join('');
  $('panelScroll').insertAdjacentHTML('afterbegin', `
    <section id="woodSheets" aria-labelledby="woodTitle" hidden>
      <h2 id="woodTitle">木片图纸 <small>3 张椴木板 · 11 片 · 单位 mm</small></h2>
      <div class="sheet-pair">${tiles}</div>
      <div class="sheet-pdf">
        <a href="${pdf}" target="_blank" rel="noopener">查看两页 PDF ↗</a>
        <a href="${pdf}" download>下载 A4 PDF</a>
      </div>
      <p>第 1 页按 100% 打印，核对 50 mm 标尺。第 2 页为示意图。</p>
    </section>`);
  document.body.insertAdjacentHTML('beforeend', `
    <dialog id="sheetDialog" aria-labelledby="sheetTitle">
      <div class="sheet-tools">
        <strong id="sheetTitle"></strong>
        <button id="sheetSwitch"></button>
        <button id="sheetClose" autofocus>关闭</button>
      </div>
      <div id="sheetScroll" tabindex="0"><img id="sheetImage" width="1365" height="1930" alt=""></div>
      <div class="sheet-tools">
        <button id="sheetZoom">放大</button>
        <a id="sheetOriginal" target="_blank" rel="noopener">原图 ↗</a>
        <a id="sheetDownload" download>下载 PNG</a>
      </div>
    </dialog>`);
  const dialog = $('sheetDialog'), image = $('sheetImage'), scroll = $('sheetScroll');
  function show(i) {
    const { title, sub, url } = sheets[i], next = (i + 1) % sheets.length;
    $('sheetTitle').textContent = title;
    $('sheetSwitch').textContent = '看' + sheets[next].title;
    $('sheetSwitch').onclick = () => show(next);
    $('sheetDownload').href = $('sheetOriginal').href = image.src = url;
    image.alt = title + ' · ' + sub;
    image.classList.remove('enlarged');
    $('sheetZoom').textContent = '放大';
    if (!dialog.open) dialog.showModal();
    scroll.scrollTo(0, 0);
  }
  // A tap enlarges the spot under the finger. The button targets the visible center.
  function zoom(x, y) {
    const fx = (scroll.scrollLeft + x) / image.clientWidth;
    const fy = (scroll.scrollTop + y) / image.clientHeight;
    const large = image.classList.toggle('enlarged');
    $('sheetZoom').textContent = large ? '适宽' : '放大';
    scroll.scrollTo(fx * image.clientWidth - x, fy * image.clientHeight - y);
  }
  image.onclick = e => {
    const bounds = scroll.getBoundingClientRect();
    zoom(e.clientX - bounds.left, e.clientY - bounds.top);
  };
  $('sheetZoom').onclick = () => zoom(scroll.clientWidth / 2, scroll.clientHeight / 2);
  $('sheetClose').onclick = () => dialog.close();
  document.querySelectorAll('#woodSheets .sheet-view').forEach((link, i) => {
    link.onclick = e => {
      if (!dialog.showModal || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
      e.preventDefault();
      show(i);
    };
  });
  return visible => {
    if (!visible && dialog.open) dialog.close();
    $('woodSheets').hidden = !visible;
  };
}
