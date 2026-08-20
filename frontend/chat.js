/**
 * بوابة القرآن — Frontend Logic
 * Supports Hero search, dynamic chat stream, history, theme toggle, and modals.
 */

const API_URL = "/ask";

// Elements
const heroSection = document.getElementById("hero-section");
const chatSection = document.getElementById("chat-section");
const chatMessages = document.getElementById("chat-messages");
const scrollContainer = document.getElementById("scroll-container");
const stickyChatInput = document.getElementById("sticky-chat-input");

const heroSearchForm = document.getElementById("hero-search-form");
const bottomSearchForm = document.getElementById("bottom-search-form");
const questionInput = document.getElementById("question-input");
const bottomQuestionInput = document.getElementById("bottom-question-input");

const newChatBtn = document.getElementById("new-chat-btn");
const chatHistoryList = document.getElementById("chat-history-list");
const themeToggle = document.getElementById("theme-toggle");

const navHome = document.getElementById("nav-home");
const navGuide = document.getElementById("nav-guide");
const navWhy = document.getElementById("nav-why");
const guideModal = document.getElementById("guide-modal");
const whyModal = document.getElementById("why-modal");

// Mobile sidebar elements
const mobileMenuBtn = document.getElementById("mobile-menu-btn");
const sidebar = document.getElementById("sidebar");
const sidebarOverlay = document.getElementById("sidebar-overlay");
const sidebarCloseBtn = document.getElementById("sidebar-close-btn");

function openSidebar() {
    if (sidebar) sidebar.classList.add("open");
    if (sidebarOverlay) sidebarOverlay.classList.add("show");
}
function closeSidebar() {
    if (sidebar) sidebar.classList.remove("open");
    if (sidebarOverlay) sidebarOverlay.classList.remove("show");
}
if (mobileMenuBtn) {
    mobileMenuBtn.addEventListener("click", openSidebar);
}
if (sidebarCloseBtn) {
    sidebarCloseBtn.addEventListener("click", closeSidebar);
}
if (sidebarOverlay) {
    sidebarOverlay.addEventListener("click", closeSidebar);
}

// ── Theme Handling (Default: Light Mode) ──
function initTheme() {
    const savedTheme = localStorage.getItem("quran_theme_pref") || "light";
    if (savedTheme === "dark") {
        document.body.classList.add("dark-theme");
        document.body.classList.remove("light-theme");
    } else {
        document.body.classList.remove("dark-theme");
        document.body.classList.add("light-theme");
    }
}

themeToggle.addEventListener("click", () => {
    const isDark = document.body.classList.contains("dark-theme");
    if (isDark) {
        document.body.classList.remove("dark-theme");
        document.body.classList.add("light-theme");
        localStorage.setItem("quran_theme_pref", "light");
    } else {
        document.body.classList.add("dark-theme");
        document.body.classList.remove("light-theme");
        localStorage.setItem("quran_theme_pref", "dark");
    }
});

// ── Modals & Nav ──
if (navGuide) {
    navGuide.addEventListener("click", (e) => {
        e.preventDefault();
        closeModals();
        guideModal.style.display = "flex";
    });
}

if (navWhy) {
    navWhy.addEventListener("click", (e) => {
        e.preventDefault();
        closeModals();
        whyModal.style.display = "flex";
    });
}

function closeModals() {
    if (guideModal) guideModal.style.display = "none";
    if (whyModal) whyModal.style.display = "none";
}

if (guideModal) {
    guideModal.addEventListener("click", (e) => {
        if (e.target === guideModal) closeModals();
    });
}

if (whyModal) {
    whyModal.addEventListener("click", (e) => {
        if (e.target === whyModal) closeModals();
    });
}

// ── Reset to Home / New Chat ──
function resetToHome() {
    heroSection.style.display = "flex";
    chatSection.style.display = "none";
    stickyChatInput.style.display = "none";
    questionInput.value = "";
    if (bottomQuestionInput) bottomQuestionInput.value = "";
    document.querySelectorAll(".history-item").forEach(el => el.classList.remove("active"));
    closeSidebar();
}

newChatBtn.addEventListener("click", resetToHome);
navHome.addEventListener("click", (e) => {
    e.preventDefault();
    resetToHome();
});

// ── Suggestion Chips ──
document.querySelectorAll(".chip").forEach(chip => {
    chip.addEventListener("click", () => {
        const query = chip.getAttribute("data-query");
        if (query) {
            handleSearch(query);
        }
    });
});

// ── History Items ──
function bindHistoryItems() {
    document.querySelectorAll(".history-item").forEach(item => {
        item.onclick = () => {
            document.querySelectorAll(".history-item").forEach(el => el.classList.remove("active"));
            item.classList.add("active");
            closeSidebar();
            const query = item.getAttribute("data-query");
            if (query) {
                handleSearch(query);
            }
        };
    });
}
bindHistoryItems();

function addHistoryEntry(query) {
    const item = document.createElement("div");
    item.className = "history-item active";
    item.setAttribute("data-query", query);
    item.innerHTML = `
        <div class="history-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                <path d="M21 11.5a8.38 8.38 0 0 1-.9 3.8 8.5 8.5 0 0 1-7.6 4.7 8.38 8.38 0 0 1-3.8-.9L3 21l1.9-5.7a8.38 8.38 0 0 1-.9-3.8 8.5 8.5 0 0 1 4.7-7.6 8.38 8.38 0 0 1 3.8-.9h.5a8.48 8.48 0 0 1 8 8v.5z"/>
            </svg>
        </div>
        <div class="history-content">
            <div class="history-title">${escapeHTML(query)}</div>
            <div class="history-time">الآن</div>
        </div>
    `;
    document.querySelectorAll(".history-item").forEach(el => el.classList.remove("active"));
    chatHistoryList.insertBefore(item, chatHistoryList.firstChild);
    bindHistoryItems();
}

// ── Form Submissions ──
heroSearchForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const query = questionInput.value.trim();
    if (query) handleSearch(query);
});

questionInput.addEventListener("keydown", (e) => {
    if (e.key === "Enter" && !e.shiftKey) {
        e.preventDefault();
        const query = questionInput.value.trim();
        if (query) handleSearch(query);
    }
});

bottomSearchForm.addEventListener("submit", (e) => {
    e.preventDefault();
    const query = bottomQuestionInput.value.trim();
    if (query) handleSearch(query);
});

// ── Main Search Handler ──
async function handleSearch(query) {
    closeSidebar();
    // Switch view to chat mode
    heroSection.style.display = "none";
    chatSection.style.display = "block";
    stickyChatInput.style.display = "block";
    
    // Clear inputs
    questionInput.value = "";
    if (bottomQuestionInput) bottomQuestionInput.value = "";

    // Add to sidebar history
    addHistoryEntry(query);

    // Append user message
    appendUserMessage(query);

    // Show loading box
    const loadingBox = showLoading();
    scrollToBottom();

    try {
        const response = await fetch(API_URL, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ question: query }),
        });

        if (!response.ok) {
            throw new Error(`HTTP ${response.status}`);
        }

        const data = await response.json();
        removeLoading(loadingBox);
        renderBotResponse(data);
    } catch (err) {
        removeLoading(loadingBox);
        appendErrorMessage(err.message);
    }

    scrollToBottom();
}

// ── Message Renderers ──
function appendUserMessage(text) {
    const msg = document.createElement("div");
    msg.className = "msg-wrapper msg-user";
    msg.innerHTML = `
        <div class="msg-bubble">${escapeHTML(text)}</div>
    `;
    chatMessages.appendChild(msg);
}

function showLoading() {
    const box = document.createElement("div");
    box.className = "msg-wrapper msg-bot";
    box.id = "active-loading";
    box.innerHTML = `
        <div class="loading-box">
            <div class="loading-spinner"></div>
            <div class="loading-text">جاري البحث في آيات الذكر الحكيم...</div>
        </div>
    `;
    chatMessages.appendChild(box);
    return box;
}

function removeLoading(el) {
    if (el && el.parentNode) {
        el.parentNode.removeChild(el);
    }
}

function renderBotResponse(data) {
    const { answer, verses, needs_scholar_review } = data;

    const msg = document.createElement("div");
    msg.className = "msg-wrapper msg-bot";

    let html = `
        <div class="msg-bubble">
            <div class="bot-header-badge">
                <span>📖</span>
                <span>بوابة القرآن</span>
            </div>
            <div class="answer-body">
                ${formatMarkdown(answer)}
            </div>
    `;

    // Verse cards
    if (verses && verses.length > 0) {
        html += `
            <div class="verse-cards-container">
                <div class="verse-cards-title">
                    <span>الآيات ذات الصلة من كتاب الله (${verses.length}):</span>
                </div>
        `;

        verses.forEach(v => {
            html += `
                <div class="verse-card-box">
                    <div class="verse-meta-tag">
                        <span>سورة ${escapeHTML(v.surah)}</span>
                        <span>•</span>
                        <span>الآية ${v.ayah}</span>
                    </div>
                    <div class="verse-arabic-text">
                        ${escapeHTML(v.text)}
                        <span class="verse-ayah-end">﴿${toArabicNumerals(v.ayah)}﴾</span>
                    </div>
                </div>
            `;
        });

        html += `</div>`;
    }

    // Fiqh warning banner
    if (needs_scholar_review) {
        html += `
            <div class="fiqh-alert-banner">
                <span class="fiqh-alert-icon">⚠️</span>
                <div>
                    <strong>تنبيه إرشادي:</strong>
                    <p>هذا السؤال ذو طابع فقهي. الآيات المعروضة أعلاه للإرشاد القرآني العام فقط، ولأخذ فتوى شرعية تخص حالتك بالتفصيل يُرجى الرجوع لدار الإفتاء أو لأهل العلم المعتمدين.</p>
                </div>
            </div>
        `;
    }

    html += `</div>`;
    msg.innerHTML = html;
    chatMessages.appendChild(msg);
}

function appendErrorMessage(err) {
    const msg = document.createElement("div");
    msg.className = "msg-wrapper msg-bot";
    msg.innerHTML = `
        <div class="msg-bubble" style="border-right: 4px solid #e53e3e;">
            <p style="color: #e53e3e; font-weight: 600;">تعذر إتمام البحث حاليًا (${escapeHTML(err)}). يُرجى المحاولة مرة أخرى.</p>
        </div>
    `;
    chatMessages.appendChild(msg);
}

// ── Helpers ──
function scrollToBottom() {
    requestAnimationFrame(() => {
        scrollContainer.scrollTop = scrollContainer.scrollHeight;
    });
}

function escapeHTML(str) {
    if (!str) return "";
    const div = document.createElement("div");
    div.textContent = str;
    return div.innerHTML;
}

function toArabicNumerals(num) {
    return String(num).replace(/[0-9]/g, d => "٠١٢٣٤٥٦٧٨٩"[d]);
}

function formatMarkdown(text) {
    if (!text) return "";
    let clean = escapeHTML(text);

    // Markdown tables
    clean = clean.replace(/\|(.+)\|/g, (match) => {
        const cells = match.split('|').filter(c => c.trim().length > 0);
        if (cells.some(c => c.includes('---'))) {
            return '';
        }
        return '<tr>' + cells.map(c => `<td>${c.trim()}</td>`).join('') + '</tr>';
    });
    clean = clean.replace(/(<tr>.+<\/tr>\s*)+/g, (m) => `<table class="markdown-table">${m}</table>`);

    // Bold
    clean = clean.replace(/\*\*(.*?)\*\*/g, '<strong>$1</strong>');
    
    // List items
    clean = clean.replace(/^\s*[-•]\s+(.*)$/gm, '<li>$1</li>');
    clean = clean.replace(/(<li>.*<\/li>\s*)+/g, '<ul>$&</ul>');

    // Paragraphs / line breaks
    clean = clean.replace(/\n\n/g, '</p><p style="margin-top:12px;">');
    clean = clean.replace(/\n/g, '<br>');

    return `<p>${clean}</p>`;
}

// Initialize on DOM load
document.addEventListener("DOMContentLoaded", () => {
    initTheme();

    const splash = document.getElementById("splash-screen");
    if (splash) {
        setTimeout(() => {
            splash.style.opacity = "0";
            setTimeout(() => {
                splash.style.display = "none";
            }, 600);
        }, 1800);
    }
});
