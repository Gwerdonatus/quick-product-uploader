document.addEventListener('DOMContentLoaded', function() {
  const backendUrl = document.getElementById('backendUrl');
  const apiToken = document.getElementById('apiToken');
  const enableAI = document.getElementById('enableAI');
  const msg = document.getElementById('msg');

  chrome.storage.local.get(['backendUrl', 'apiToken', 'enableAI'], (items) => {
    if (items.backendUrl) backendUrl.value = items.backendUrl;
    if (items.apiToken) apiToken.value = items.apiToken;
    if (items.enableAI) enableAI.checked = items.enableAI;
  });

  document.getElementById('saveBtn').addEventListener('click', () => {
    chrome.storage.local.set({
      backendUrl: backendUrl.value.trim(),
      apiToken: apiToken.value.trim(),
      enableAI: enableAI.checked
    }, () => {
      msg.innerText = 'Saved';
      setTimeout(()=> msg.innerText = '', 2000);
    });
  });
});
