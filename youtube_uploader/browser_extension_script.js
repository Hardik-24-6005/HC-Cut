// ==UserScript==
// @name         HC-Cut to YouTube Studio Auto Uploader
// @namespace    http://tampermonkey.net/
// @version      2.0
// @description  Automatically fills in titles, descriptions, hashtags & settings from HC-Cut in YouTube Studio
// @author       Antigravity
// @match        https://studio.youtube.com/*
// @match        http://127.0.0.1:8765/*
// @match        http://localhost:8765/*
// @grant        GM_setValue
// @grant        GM_getValue
// ==/UserScript==

(function () {
  "use strict";

  // When running on HC-Cut: listen or sync queue
  if (location.host.includes("8765")) {
    console.log("[HC-Cut-YT] HC-Cut detected. Ready to bridge upload queues.");
    window.addEventListener("storage", (e) => {
      if (e.key === "hccut_yt_upload_queue") {
        try {
          if (typeof GM_setValue !== "undefined") {
            GM_setValue("hccut_yt_queue", e.newValue);
          }
        } catch (err) {}
      }
    });
    return;
  }

  // When running on YouTube Studio:
  function getQueue() {
    try {
      let raw =
        (typeof GM_getValue !== "undefined" ? GM_getValue("hccut_yt_queue") : null) ||
        localStorage.getItem("hccut_yt_upload_queue");
      return raw ? JSON.parse(raw) : [];
    } catch (e) {
      return [];
    }
  }

  function getCurrentIndex() {
    return parseInt(localStorage.getItem("hccut_yt_upload_idx") || "0", 10);
  }

  function setQueueIndex(idx) {
    localStorage.setItem("hccut_yt_upload_idx", idx.toString());
  }

  // Floating UI for easy control
  function injectUI() {
    if (document.getElementById("yt-hccut-bar")) return;

    const queue = getQueue();
    const curIdx = getCurrentIndex();
    const currentClip = queue[curIdx] || null;

    const bar = document.createElement("div");
    bar.id = "yt-hccut-bar";
    bar.style.position = "fixed";
    bar.style.top = "70px";
    bar.style.right = "20px";
    bar.style.zIndex = "999999";
    bar.style.backgroundColor = "#0e131e";
    bar.style.color = "#ebeffe";
    bar.style.padding = "14px 18px";
    bar.style.borderRadius = "12px";
    bar.style.boxShadow = "0 6px 20px rgba(0,0,0,0.6)";
    bar.style.border = "1px solid rgba(125,151,252,0.3)";
    bar.style.fontFamily = "sans-serif";
    bar.style.fontSize = "13px";
    bar.style.display = "flex";
    bar.style.flexDirection = "column";
    bar.style.gap = "10px";
    bar.style.minWidth = "280px";

    const titleDisplay = currentClip ? currentClip.title : "No clip active in queue";
    const countDisplay = queue.length ? `Clip ${curIdx + 1} of ${queue.length}` : "No queue";

    bar.innerHTML = `
            <div style="font-weight: bold; display: flex; justify-content: space-between; align-items: center;">
                <span style="color:#335afa">🎬 HC-Cut YouTube Helper</span>
                <span id="yt-hccut-close" style="cursor: pointer; padding: 2px 6px;">✕</span>
            </div>
            <div style="font-size: 11px; color: #b7bece;">${countDisplay}</div>
            <div id="yt-hccut-curr" style="font-size: 12px; font-weight: 500; max-width: 260px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;">${titleDisplay}</div>
            <div id="yt-hccut-status" style="color: #607ffb; font-size: 11px;">Waiting for Upload Dialog...</div>
            <div style="display: flex; gap: 8px;">
                <button id="yt-hccut-btn-fill" style="flex:1; background: #335afa; border: none; color: white; padding: 8px 12px; border-radius: 6px; cursor: pointer; font-weight: 600;">Fill Clip Details</button>
                <button id="yt-hccut-btn-next" style="background: rgba(255,255,255,0.15); border: none; color: white; padding: 8px 12px; border-radius: 6px; cursor: pointer;">Next Step</button>
            </div>
        `;

    document.body.appendChild(bar);

    document.getElementById("yt-hccut-close").onclick = () => bar.remove();
    document.getElementById("yt-hccut-btn-fill").onclick = () => fillCurrentClip();
    document.getElementById("yt-hccut-btn-next").onclick = () => clickNext();
  }

  function setContent(el, text) {
    if (!el) return false;
    el.focus();
    el.innerText = text;
    el.dispatchEvent(new Event("input", { bubbles: true }));
    el.dispatchEvent(new Event("change", { bubbles: true }));
    return true;
  }

  function fillCurrentClip() {
    const queue = getQueue();
    const curIdx = getCurrentIndex();
    const clip = queue[curIdx];

    if (!clip) {
      alert(
        "No clip loaded in HC-Cut upload queue! Select clips in HC-Cut and click 'YouTube Upload' first.",
      );
      return;
    }

    // Fill Title
    const titleEl = document.querySelector(
      '#textbox[aria-label*="title" i], ytcp-social-suggestions-textbox[aria-label*="title" i] #textbox',
    );
    if (titleEl && clip.title) {
      setContent(titleEl, clip.title);
    }

    // Fill Description
    const descEls = document.querySelectorAll(
      'ytcp-video-metadata-editor #description-container #textbox, #textbox[aria-label*="description" i], ytcp-social-suggestions-textbox[aria-label*="description" i] #textbox',
    );
    if (descEls.length > 0 && clip.description) {
      setContent(descEls[0], clip.description);
    }

    // Audience: Not made for kids
    const kidsRadio = document.querySelector('tp-yt-paper-radio-button[name="VIDEO_MADE_FOR_KIDS_NOT_MFK"]');
    if (kidsRadio) kidsRadio.click();

    const statusEl = document.getElementById("yt-hccut-status");
    if (statusEl) {
      statusEl.innerText = `Details filled for clip #${curIdx + 1}!`;
      statusEl.style.color = "#4ade80";
    }

    // Advance to next index for the next upload
    if (curIdx + 1 < queue.length) {
      setQueueIndex(curIdx + 1);
    }
  }

  function clickNext() {
    const nextBtn = document.querySelector("#next-button");
    if (nextBtn && !nextBtn.disabled) nextBtn.click();
  }

  setInterval(() => {
    if (document.querySelector("ytcp-uploads-dialog")) {
      injectUI();
    }
  }, 1500);
})();
