(function () {
  function getMetaContent(name) {
    const m = document.querySelector(`meta[name="${name}"]`) || document.querySelector(`meta[property="${name}"]`);
    return m ? m.content : null;
  }

  function trySelectors(selectors) {
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (el) {
        if (el.tagName === 'IMG') return el.src;
        return el.innerText.trim();
      }
    }
    return null;
  }

  function extractPrice() {
    const selectors = [
      'meta[property="product:price:amount"]',
      '[itemprop="price"]',
      '.price',
      '.product-price',
      '.woocommerce-Price-amount',
      '.price-ins'
    ];
    for (const sel of selectors) {
      const el = document.querySelector(sel);
      if (!el) continue;
      if (el.content) return el.content.trim();
      return el.innerText.trim();
    }
    const text = document.body.innerText;
    const m = text.match(/(₦|\$|£|€)\s?[0-9,]+(\.[0-9]{2})?/);
    return m ? m[0] : '';
  }

  function extractImage() {
    const candidates = [
      'meta[property="og:image"]',
      '.product-image img',
      '.woocommerce-product-gallery__image img',
      '.item img',
      '.product-main-image img',
      '.slick-slide img',
      'img#image',
      'img'
    ];
    for (const sel of candidates) {
      const el = document.querySelector(sel);
      if (el) return el.content || el.src;
    }
    return '';
  }

  function extractTitle() {
    return getMetaContent('og:title') ||
      getMetaContent('twitter:title') ||
      trySelectors(['h1.product-title', 'h1', '.product_title', '.product-name']) ||
      document.title;
  }

  function extractDescription() {
    return getMetaContent('og:description') ||
      getMetaContent('description') ||
      trySelectors(['.product-description', '.description', '#description']) || '';
  }

  function extractProduct() {
    return {
      title: extractTitle(),
      price: extractPrice(),
      image: extractImage(),
      description: extractDescription(),
      source: location.href
    };
  }

  chrome.runtime.onMessage.addListener((request, sender, sendResponse) => {
    if (request?.action === 'extract_product') {
      const product = extractProduct();
      sendResponse({ success: true, product });
    }
  });
})();
