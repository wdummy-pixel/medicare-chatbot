/**
 * Medicare Chatbot Widget Loader
 * Embed this script in any website to load the chatbot widget
 * 
 * Usage:
 * <script
 *   src="https://your-domain.com/widget-loader.js"
 *   data-hospital-id="1"
 *   data-api-url="http://192.168.3.204:8100"
 *   data-widget-url="http://localhost:5173"
 *   data-position="right"
 *   data-primary-color="#3B82F6"
 * ></script>
 */

(function() {
  'use strict';

  // Get script tag and configuration
  const scriptTag = document.currentScript || document.querySelector('script[src*="widget-loader.js"]');
  
  const config = {
    hospitalId: scriptTag?.getAttribute('data-hospital-id') || '2',
    apiUrl: scriptTag?.getAttribute('data-api-url') || 'http://192.168.3.204:8100',
    widgetUrl: scriptTag?.getAttribute('data-widget-url') || 'http://localhost:5173',
    position: scriptTag?.getAttribute('data-position') || 'right',
    primaryColor: scriptTag?.getAttribute('data-primary-color') || '#3B82F6',
  };

  // Wait for DOM to be ready
  function onDOMReady(callback) {
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', callback);
    } else {
      callback();
    }
  }

  // Create and inject iframe
  function injectChatbotWidget() {
    // Create iframe container
    const container = document.createElement('div');
    container.id = 'medicare-chatbot-widget';
    container.style.cssText = `
      position: fixed;
      bottom: 0;
      ${config.position}: 0;
      width: 100%;
      height: 100%;
      border: none;
      z-index: 9999;
      pointer-events: none;
    `;

    // Create iframe
    const iframe = document.createElement('iframe');
    iframe.id = 'medicare-chatbot-iframe';
    iframe.src = `${config.widgetUrl}?hospitalId=${config.hospitalId}&apiUrl=${encodeURIComponent(config.apiUrl)}&primaryColor=${encodeURIComponent(config.primaryColor)}`;
    iframe.style.cssText = `
      width: 100%;
      height: 100%;
      border: none;
      background: transparent;
    `;
    iframe.setAttribute('allow', 'microphone; camera');
    iframe.setAttribute('allowtransparency', 'true');

    // Append iframe to container
    container.appendChild(iframe);

    // Append container to body
    document.body.appendChild(container);

    // Enable pointer events on iframe only
    iframe.style.pointerEvents = 'auto';

    console.log('Medicare Chatbot Widget loaded successfully');
    console.log('Configuration:', config);
  }

  // Initialize
  onDOMReady(function() {
    // Check if widget already exists
    if (document.getElementById('medicare-chatbot-widget')) {
      console.warn('Medicare Chatbot Widget already loaded');
      return;
    }

    // Inject widget
    injectChatbotWidget();
  });

  // Expose API for parent page communication
  window.MedicareChatbot = {
    open: function() {
      const iframe = document.getElementById('medicare-chatbot-iframe');
      if (iframe && iframe.contentWindow) {
        iframe.contentWindow.postMessage({ type: 'OPEN_CHAT' }, '*');
      }
    },
    close: function() {
      const iframe = document.getElementById('medicare-chatbot-iframe');
      if (iframe && iframe.contentWindow) {
        iframe.contentWindow.postMessage({ type: 'CLOSE_CHAT' }, '*');
      }
    },
    toggle: function() {
      const iframe = document.getElementById('medicare-chatbot-iframe');
      if (iframe && iframe.contentWindow) {
        iframe.contentWindow.postMessage({ type: 'TOGGLE_CHAT' }, '*');
      }
    },
  };
})();
