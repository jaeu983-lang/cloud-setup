'use strict';

const terminal = document.querySelector('iframe');
const note = document.querySelector('[role=status]');
document.querySelector('#paste').onclick = () => terminal.contentWindow.shellinabox?.pasteBrowserFnc();
document.querySelector('#enter').onclick = () => terminal.contentWindow.shellinabox?.keysPressed('\r');

// Only a deliberate tap copies the one visible result. Never submit or persist it.
document.querySelector('#copy').onclick = async () => {
  const screens = terminal.contentDocument.querySelectorAll('#console,#alt_console');
  const screen = [...screens].find(el => el.getClientRects().length);
  if (!screen) return;
  const rows = Array.from(screen.children, row => row.textContent.replace(/[\s\u200b-\u200d\ufeff]/g, ''));
  const starts = rows.flatMap((row, i) => row.includes('sk-ant-oat') ? [i] : []);
  if (starts.length !== 1) {
    note.textContent = '발급된 토큰 한 개가 화면에 표시된 뒤 눌러 주세요.';
    return;
  }
  let i = starts[0];
  let value = rows[i].slice(rows[i].indexOf('sk-ant-oat'));
  while (++i < rows.length && /^[A-Za-z0-9_-]+={0,2}$/.test(rows[i]) &&
         !/^(?:Storethis|Setthis|YourOAuth|Usethis|ToUse)/i.test(rows[i])) {
    value += rows[i];
  }
  if (!/^sk-ant-oat\d+-[A-Za-z0-9_-]{60,}={0,2}$/.test(value)) {
    note.textContent = '토큰 전체를 확인하지 못해 복사하지 않았습니다.';
    return;
  }
  try {
    await navigator.clipboard.writeText(value);
    note.textContent = '복사 완료 · HTTP 시크릿에 붙여 넣은 뒤 이 탭을 닫으세요.';
  } catch {
    note.textContent = '클립보드 접근이 차단됐습니다. Chrome에서 열어 주세요.';
  }
};
