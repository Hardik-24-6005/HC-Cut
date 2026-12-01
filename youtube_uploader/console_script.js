javascript: (function () {
  // Check if queue exists in localStorage or ask user to paste JSON
  let raw = localStorage.getItem("hccut_yt_upload_queue");
  let queue = [];
  try {
    if (raw) queue = JSON.parse(raw);
  } catch (e) {}

  if (!queue || !queue.length) {
    let pasted = prompt("Paste the content of your downloaded youtube_upload_queue.json here:");
    if (pasted) {
      try {
        queue = JSON.parse(pasted);
        localStorage.setItem("hccut_yt_upload_queue", JSON.stringify(queue));
        localStorage.setItem("hccut_yt_upload_idx", "0");
      } catch (err) {
        alert("Invalid JSON format!");
        return;
      }
    } else {
      alert("No clips queue found! Select clips in HC-Cut and click 'YouTube Upload' first.");
      return;
    }
  }

  let curIdx = parseInt(localStorage.getItem("hccut_yt_upload_idx") || "0", 10);
  if (curIdx >= queue.length) curIdx = 0;
  const clip = queue[curIdx];

  // Remove old bar if exists
  const old = document.getElementById("yt-hccut-bar");
  if (old) old.remove();

  // Create floating control bar
  const bar = document.createElement("div");
  bar.id = "yt-hccut-bar";
  bar.style.position = "fixed";
  bar.style.top = "70px";
  bar.style.right = "24px";
  bar.style.zIndex = "9999999";
  bar.style.backgroundColor = "#0E131E";
  bar.style.color = "#EBEFFE";
  bar.style.padding = "16px";
  bar.style.borderRadius = "14px";
  bar.style.boxShadow = "0 8px 30px rgba(0,0,0,0.7)";
  bar.style.border = "1px solid rgba(125,151,252,0.4)";
  bar.style.fontFamily = "system-ui, sans-serif";
  bar.style.fontSize = "13px";
  bar.style.width = "320px";
  bar.style.display = "flex";
  bar.style.flexDirection = "column";
  bar.style.gap = "10px";

  bar.innerHTML = `
        <div style="display:flex; justify-content:space-between; align-items:center; font-weight:bold;">
            <span style="color:#335AFA; font-size:14px;">⚡ HC-Cut YouTube Helper</span>
            <span id="yt-pc-close" style="cursor:pointer; font-size:16px; opacity:0.8;">✕</span>
        </div>
        <div style="font-size:11px; color:#B7BECE;">Clip ${curIdx + 1} of ${queue.length}</div>
        <div style="background:#151B2A; padding:8px 10px; border-radius:8px; border:1px solid rgba(125,151,252,0.2);">
            <div style="font-weight:600; font-size:12px; margin-bottom:4px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap;">${clip.title}</div>
            <div style="font-size:11px; opacity:0.8; max-height:40px; overflow:hidden;">${clip.description || "(No description)"}</div>
        </div>
        <div id="yt-pc-status" style="font-size:11px; color:#607FFB;">1. Drop video file into Upload dialog<br>2. Click 'Fill Details'</div>
        <div style="display:flex; gap:8px;">
            <button id="yt-pc-fill" style="flex:1; background:#335AFA; color:#fff; border:none; padding:8px 12px; border-radius:8px; font-weight:600; cursor:pointer;">Fill Details</button>
            <button id="yt-pc-next" style="background:rgba(235,239,254,0.15); color:#fff; border:none; padding:8px 12px; border-radius:8px; cursor:pointer;">Next Step</button>
        </div>
    `;

  document.body.appendChild(bar);
  document.getElementById("yt-pc-close").onclick = () => bar.remove();

  function setContent(el, text) {
    if (!el) return false;
    el.focus();
    document.execCommand("selectAll", false, null);
    document.execCommand("insertText", false, text);
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }

  document.getElementById("yt-pc-fill").onclick = () => {
    // Title
    const titleEl = document.querySelector(
      '#textbox[aria-label*="title" i], ytcp-social-suggestions-textbox[aria-label*="title" i] #textbox, ytcp-mention-input[aria-label*="title" i] #textbox',
    );
    if (titleEl && clip.title) {
      setContent(titleEl, clip.title);
    }

    // Description
    const descEls = document.querySelectorAll(
      '#textbox[aria-label*="description" i], ytcp-social-suggestions-textbox[aria-label*="description" i] #textbox, ytcp-mention-input[aria-label*="description" i] #textbox',
    );
    if (descEls.length > 0 && clip.description) {
      setContent(descEls[descEls.length - 1], clip.description);
    }

    // Audience: Not made for kids
    const kidsRadio = document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]');
    if (kidsRadio) kidsRadio.click();

    document.getElementById("yt-pc-status").innerHTML =
      `<span style="color:#4ADE80;">✓ Title, Description & Audience filled!</span>`;

    // Advance queue index
    if (curIdx + 1 < queue.length) {
      localStorage.setItem("hccut_yt_upload_idx", (curIdx + 1).toString());
    }
  };

  document.getElementById("yt-pc-next").onclick = () => {
    const nextBtn = document.querySelector("#next-button");
    if (nextBtn && !nextBtn.disabled) {
      nextBtn.click();
      document.getElementById("yt-pc-status").innerText = "Advanced to next step.";
    }
  };
})();
