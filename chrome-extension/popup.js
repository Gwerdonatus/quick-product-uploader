// ------------------------------
// Utility: Get active tab
// ------------------------------
async function getActiveTab() {
  return new Promise(resolve =>
    chrome.tabs.query({ active: true, currentWindow: true }, tabs => resolve(tabs[0]))
  );
}

// ------------------------------
// Utility: Set status message
// ------------------------------
function setStatus(msg) {
  const statusEl = document.getElementById("status");
  if (statusEl) statusEl.innerText = msg;
}

// ------------------------------
// Safe sendMessage wrapper
// ------------------------------
function sendMessageToBackground(msg) {
  return new Promise(resolve => {
    chrome.runtime.sendMessage(msg, resp => {
      if (chrome.runtime.lastError) {
        console.error(chrome.runtime.lastError.message);
        resolve({ success: false, error: chrome.runtime.lastError.message });
      } else {
        resolve(resp);
      }
    });
  });
}

// ------------------------------
// Fill store dropdown
// ------------------------------
async function fillStores() {
  const items = await chrome.storage.local.get(["backendUrl", "apiToken"]);
  const backendUrl = items.backendUrl;
  const apiToken = items.apiToken;
  const sel = document.getElementById("storeSelect");

  sel.innerHTML = "<option>Loading…</option>";

  if (!backendUrl || !apiToken) {
    sel.innerHTML = "<option value=''>Configure backend in settings</option>";
    sel.disabled = true;
    return;
  }

  sel.disabled = false;

  try {
    const res = await fetch(backendUrl.replace(/\/$/, "") + "/api/stores/", {
      headers: { Authorization: "Token " + apiToken },
    });

    if (!res.ok) throw new Error("Store fetch failed");

    const data = await res.json();

    sel.innerHTML = "<option value=''>Select store</option>";
    data.forEach(s => {
      const opt = document.createElement("option");
      opt.value = s.id;
      opt.innerText = `${s.name} (${s.store_type})`;
      sel.appendChild(opt);
    });
  } catch (e) {
    console.error("fetch stores error", e);
    sel.innerHTML = "<option>Error loading stores</option>";
  }
}

// ------------------------------
// Detect product on page
// ------------------------------
async function detectProduct() {
  setStatus("Detecting product…");

  const tab = await getActiveTab();

  chrome.tabs.sendMessage(tab.id, { action: "extract_product" }, resp => {
    if (!resp || !resp.product) {
      setStatus("No product detected — fill manually.");
      return;
    }

    const p = resp.product;
    document.getElementById("title").value = p.title || "";
    document.getElementById("price").value = p.price || "";
    document.getElementById("image").value = p.image || "";
    document.getElementById("description").value = p.description || "";

    setStatus("Product detected.");
  });
}

// ------------------------------
// Upload product
// ------------------------------
async function handleUpload(push = false) {
  setStatus(push ? "Pushing to store…" : "Uploading…");

  const tab = await getActiveTab();
  const rawPrice = document.getElementById("price").value;
  const price = parseFloat(rawPrice.replace(/[^\d.]/g, ""));
  const sourceUrl = tab.url;

  const product = {
    title: document.getElementById("title").value,
    price: price,
    description: document.getElementById("description").value,
    image_url: document.getElementById("image").value,
    source_url: sourceUrl,
  };

  const storeId = document.getElementById("storeSelect").value;
  const aiRewrite = document.getElementById("aiRewrite").checked;

  const resp = await sendMessageToBackground({
    action: push ? "push_product" : "upload_product",
    product,
    store_id: storeId,
    ai_rewrite: aiRewrite,
  });

  const resultEl = document.getElementById("result");

  if (!resp) {
    resultEl.innerText = "No response from backend.";
    setStatus("Error.");
    return;
  }

  if (resp.success) {
    resultEl.innerText = push ? "✔ Product pushed to store!" : "✔ Upload successful!";
    setStatus("Done.");
  } else {
    resultEl.innerText = "✖ Error: " + resp.error;
    setStatus("Error.");
  }
}

// ------------------------------
// DOMContentLoaded
// ------------------------------
document.addEventListener("DOMContentLoaded", async () => {
  await detectProduct();
  await fillStores();

  document.getElementById("openOptions").addEventListener("click", () => {
    chrome.runtime.openOptionsPage();
  });

  document.getElementById("uploadBtn").addEventListener("click", () => handleUpload(false));
  document.getElementById("pushBtn").addEventListener("click", () => handleUpload(true));
});
