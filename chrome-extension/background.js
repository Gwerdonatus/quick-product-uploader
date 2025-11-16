async function getConfig() {
  return new Promise(res => chrome.storage.local.get(['backendUrl', 'apiToken', 'enableAI'], res));
}

chrome.runtime.onMessage.addListener((msg, sender, sendResponse) => {
  if (msg.action === 'upload_product' || msg.action === 'push_product') {
    handleUpload(msg).then(r => sendResponse({ success: true, message: r }))
                      .catch(e => sendResponse({ success: false, error: String(e) }));
    return true;
  }
});

async function handleUpload(msg) {
  const { product, store_id, ai_rewrite } = msg;
  const cfg = await getConfig();
  const backendUrl = (cfg.backendUrl || '').replace(/\/$/, '');
  const apiToken = cfg.apiToken;
  if (!backendUrl || !apiToken) throw new Error('Backend URL or API token not configured.');

  const endpoint = backendUrl + '/api/upload/';
  const payload = { product, ai_rewrite: ai_rewrite && cfg.enableAI ? true : false };
  if (store_id) payload.store_id = store_id;
  if (msg.action === 'push_product') payload.push_to_store = true;

  const res = await fetch(endpoint, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      'Authorization': 'Token ' + apiToken
    },
    body: JSON.stringify(payload)
  });

  if (!res.ok) {
    const text = await res.text();
    throw new Error('Server returned ' + res.status + ': ' + text);
  }

  return await res.json();
}
