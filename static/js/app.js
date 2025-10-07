// API Base URL
const API_BASE = '';

// Current page for pagination
let currentPage = 1;
let currentSource = 'twitter';
let currentFilters = {};

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    loadStats();
    setupEventListeners();
    setDefaultDates();
    setupModal();
});

// Setup event listeners
function setupEventListeners() {
    document.getElementById('start-crawl-btn').addEventListener('click', startCrawl);
    document.getElementById('load-data-btn').addEventListener('click', () => loadData());
}

// Setup modal
function setupModal() {
    const modal = document.getElementById('detail-modal');
    const closeBtn = document.querySelector('.modal-close');

    // Close modal when clicking X
    closeBtn.onclick = () => {
        modal.style.display = 'none';
    };

    // Close modal when clicking outside
    window.onclick = (event) => {
        if (event.target === modal) {
            modal.style.display = 'none';
        }
    };

    // Close modal with ESC key
    document.addEventListener('keydown', (event) => {
        if (event.key === 'Escape' && modal.style.display === 'block') {
            modal.style.display = 'none';
        }
    });
}

// Set default dates (last 7 days)
function setDefaultDates() {
    const today = new Date();
    const weekAgo = new Date(today);
    weekAgo.setDate(weekAgo.getDate() - 7);

    const formatDate = (date) => date.toISOString().split('T')[0];

    document.getElementById('end-date').value = formatDate(today);
    document.getElementById('start-date').value = formatDate(weekAgo);
    document.getElementById('view-end-date').value = formatDate(today);
    document.getElementById('view-start-date').value = formatDate(weekAgo);
}

// Load statistics
async function loadStats() {
    try {
        const response = await fetch(`${API_BASE}/api/stats`);
        const stats = await response.json();

        document.getElementById('stat-twitter').textContent = stats.twitter || 0;
        document.getElementById('stat-bbc').textContent = stats.bbc || 0;
        document.getElementById('stat-reddit').textContent = stats.reddit || 0;
    } catch (error) {
        console.error('Error loading stats:', error);
    }
}

// Start crawling
async function startCrawl() {
    const crawlType = document.getElementById('crawl-type-select').value;
    const source = document.getElementById('source-select').value;
    const startDate = document.getElementById('start-date').value;
    const endDate = document.getElementById('end-date').value;
    const btn = document.getElementById('start-crawl-btn');
    const statusDiv = document.getElementById('crawl-status');
    const statusText = document.getElementById('status-text');

    // Disable button
    btn.disabled = true;
    btn.textContent = '크롤링 중...';

    // Show status
    statusDiv.style.display = 'block';
    statusDiv.className = 'status-message';
    statusText.textContent = '크롤링을 시작합니다...';

    try {
        const response = await fetch(`${API_BASE}/api/crawl`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({
                crawl_type: crawlType,
                source,
                start_date: startDate || null,
                end_date: endDate || null
            })
        });

        if (!response.ok) {
            throw new Error('크롤링 시작 실패');
        }

        statusText.textContent = '크롤링이 백그라운드에서 실행 중입니다...';
        statusDiv.className = 'status-message success';

        // Poll for status
        pollCrawlStatus();

    } catch (error) {
        statusText.textContent = `오류: ${error.message}`;
        statusDiv.className = 'status-message error';
        btn.disabled = false;
        btn.textContent = '크롤링 시작';
    }
}

// Poll crawl status
async function pollCrawlStatus() {
    const statusDiv = document.getElementById('crawl-status');
    const statusText = document.getElementById('status-text');
    const btn = document.getElementById('start-crawl-btn');

    const interval = setInterval(async () => {
        try {
            const response = await fetch(`${API_BASE}/api/crawl/status`);
            const status = await response.json();

            if (!status.is_running) {
                clearInterval(interval);
                statusText.textContent = '크롤링 완료! 통계를 업데이트합니다...';
                statusDiv.className = 'status-message success';
                btn.disabled = false;
                btn.textContent = '크롤링 시작';

                // Reload stats
                setTimeout(() => {
                    loadStats();
                    statusDiv.style.display = 'none';
                }, 2000);
            } else {
                statusText.textContent = `${status.current_source} 크롤링 중... ${status.progress}`;
            }
        } catch (error) {
            clearInterval(interval);
            statusText.textContent = '상태 확인 실패';
            statusDiv.className = 'status-message error';
            btn.disabled = false;
            btn.textContent = '크롤링 시작';
        }
    }, 2000);
}

// Load data
async function loadData(page = 1) {
    currentSource = document.getElementById('view-source-select').value;
    const startDate = document.getElementById('view-start-date').value;
    const endDate = document.getElementById('view-end-date').value;
    const container = document.getElementById('data-container');

    currentPage = page;
    currentFilters = { startDate, endDate };

    container.innerHTML = '<p class="empty-message">데이터를 불러오는 중...</p>';

    try {
        let url = `${API_BASE}/api/data/${currentSource}?page=${page}`;
        if (startDate) url += `&start_date=${startDate}`;
        if (endDate) url += `&end_date=${endDate}`;

        const response = await fetch(url);
        const result = await response.json();

        if (result.data.length === 0) {
            container.innerHTML = '<p class="empty-message">데이터가 없습니다.</p>';
            document.getElementById('pagination').style.display = 'none';
            return;
        }

        // Render data
        renderData(result.data, currentSource);

        // Render pagination
        renderPagination(result.page, result.total_pages);

    } catch (error) {
        container.innerHTML = `<p class="empty-message" style="color: red;">오류: ${error.message}</p>`;
    }
}

// Render data based on source
function renderData(data, source) {
    const container = document.getElementById('data-container');
    container.innerHTML = '';

    data.forEach(item => {
        const div = document.createElement('div');
        div.className = 'data-item';

        if (source === 'twitter') {
            div.innerHTML = `
                <div class="data-item-header">
                    <div class="data-item-title">@${item.username}</div>
                    <div class="data-item-date">${formatDate(item.posted_date)}</div>
                </div>
                <div class="data-item-content">${escapeHtml(truncate(item.content, 200))}</div>
                <div class="data-item-meta">
                    <span>❤️ ${item.likes}</span>
                    <span>🔁 ${item.retweets}</span>
                    <span>💬 ${item.replies}</span>
                    <a href="${item.url}" target="_blank" class="data-item-link" onclick="event.stopPropagation()">트윗 보기 →</a>
                </div>
            `;
        } else if (source === 'bbc') {
            div.innerHTML = `
                <div class="data-item-header">
                    <div class="data-item-title">${escapeHtml(item.title)}</div>
                    <div class="data-item-date">${formatDate(item.published_date)}</div>
                </div>
                <div class="data-item-content">${escapeHtml(truncate(item.content, 200))}</div>
                <div class="data-item-meta">
                    <span>작성자: ${item.author || 'Unknown'}</span>
                    <a href="${item.url}" target="_blank" class="data-item-link" onclick="event.stopPropagation()">기사 보기 →</a>
                </div>
            `;
        } else if (source === 'reddit') {
            div.innerHTML = `
                <div class="data-item-header">
                    <div class="data-item-title">${escapeHtml(item.title)}</div>
                    <div class="data-item-date">${formatDate(item.posted_date)}</div>
                </div>
                <div class="data-item-content">r/${item.subreddit} • u/${item.author}</div>
                ${item.content ? `<div class="data-item-content">${escapeHtml(truncate(item.content, 200))}</div>` : ''}
                <div class="data-item-meta">
                    <span>⬆️ ${item.score}</span>
                    <span>💬 ${item.num_comments}</span>
                    <a href="${item.url}" target="_blank" class="data-item-link" onclick="event.stopPropagation()">게시글 보기 →</a>
                </div>
            `;
        }

        // Add click event to show modal
        div.addEventListener('click', () => showDetailModal(item, source));

        container.appendChild(div);
    });
}

// Show detail modal
async function showDetailModal(item, source) {
    const modal = document.getElementById('detail-modal');
    const modalBody = document.getElementById('modal-body');

    let content = '';

    if (source === 'twitter') {
        content = `
            <div class="modal-header">
                <div class="modal-title">@${escapeHtml(item.username)}</div>
                <div class="modal-meta">
                    <div class="modal-meta-item">
                        <span>🕐</span>
                        <span>${formatDate(item.posted_date)}</span>
                    </div>
                    ${item.user_id ? `<div class="modal-meta-item"><span>User ID:</span><span>${escapeHtml(item.user_id)}</span></div>` : ''}
                </div>
            </div>
            <div class="modal-content-body">${escapeHtml(item.content)}</div>
            <div class="modal-stats">
                <div class="modal-stat-item">
                    <span>❤️</span>
                    <span>${item.likes.toLocaleString()}</span>
                </div>
                <div class="modal-stat-item">
                    <span>🔁</span>
                    <span>${item.retweets.toLocaleString()}</span>
                </div>
                <div class="modal-stat-item">
                    <span>💬</span>
                    <span>${item.replies.toLocaleString()}</span>
                </div>
            </div>
            <a href="${item.url}" target="_blank" class="modal-link">원본 트윗 보기 →</a>
            <div id="replies-section" style="margin-top: 20px;">
                <button class="btn-load-comments" onclick="loadTwitterReplies('${item.tweet_id}')">
                    답글 보기
                </button>
            </div>
        `;
    } else if (source === 'bbc') {
        content = `
            <div class="modal-header">
                <div class="modal-title">${escapeHtml(item.title)}</div>
                <div class="modal-meta">
                    <div class="modal-meta-item">
                        <span>📅</span>
                        <span>${formatDate(item.published_date)}</span>
                    </div>
                    ${item.author ? `<div class="modal-meta-item"><span>✍️</span><span>${escapeHtml(item.author)}</span></div>` : ''}
                    <div class="modal-meta-item">
                        <span>🔍</span>
                        <span>${escapeHtml(item.keywords || 'N/A')}</span>
                    </div>
                </div>
            </div>
            <div class="modal-content-body">${escapeHtml(item.content)}</div>
            <a href="${item.url}" target="_blank" class="modal-link">원본 기사 보기 →</a>
        `;
    } else if (source === 'reddit') {
        content = `
            <div class="modal-header">
                <div class="modal-title">${escapeHtml(item.title)}</div>
                <div class="modal-meta">
                    <div class="modal-meta-item">
                        <span>📍</span>
                        <span>r/${escapeHtml(item.subreddit)}</span>
                    </div>
                    <div class="modal-meta-item">
                        <span>👤</span>
                        <span>u/${escapeHtml(item.author)}</span>
                    </div>
                    <div class="modal-meta-item">
                        <span>🕐</span>
                        <span>${formatDate(item.posted_date)}</span>
                    </div>
                </div>
            </div>
            ${item.content ? `<div class="modal-content-body">${escapeHtml(item.content)}</div>` : '<p style="color: #999; font-style: italic;">본문 내용이 없습니다.</p>'}
            <div class="modal-stats">
                <div class="modal-stat-item">
                    <span>⬆️ Score:</span>
                    <span>${item.score.toLocaleString()}</span>
                </div>
                <div class="modal-stat-item">
                    <span>💬 Comments:</span>
                    <span>${item.num_comments.toLocaleString()}</span>
                </div>
            </div>
            <a href="${item.url}" target="_blank" class="modal-link">원본 게시글 보기 →</a>
            <div id="comments-section" style="margin-top: 20px;">
                <button class="btn-load-comments" onclick="loadRedditComments('${item.post_id}')">
                    댓글 ${item.num_comments}개 보기
                </button>
            </div>
        `;
    }

    modalBody.innerHTML = content;
    modal.style.display = 'block';
}

// Load Twitter replies
async function loadTwitterReplies(tweetId) {
    const repliesSection = document.getElementById('replies-section');

    // Show loading state
    repliesSection.innerHTML = '<h3 style="margin-bottom: 15px;">답글 로딩 중...</h3>';

    try {
        const response = await fetch(`${API_BASE}/api/twitter/replies/${tweetId}`);
        const data = await response.json();
        const replies = data.replies;

        if (replies.length === 0) {
            repliesSection.innerHTML = '<h3 style="margin-bottom: 15px;">답글</h3><p style="color: #999; font-style: italic;">답글이 없습니다.</p>';
            return;
        }

        let html = `<h3 style="margin-bottom: 15px;">답글 (${replies.length})</h3>`;
        html += '<div class="comments-container">';

        replies.forEach(reply => {
            html += `
                <div class="comment-item">
                    <div class="comment-header">
                        <span class="comment-author">@${escapeHtml(reply.username)}</span>
                        <span class="comment-meta">❤️ ${reply.likes} • 🔁 ${reply.retweets} • ${formatDate(reply.posted_date)}</span>
                    </div>
                    <div class="comment-content">${escapeHtml(reply.content)}</div>
                </div>
            `;
        });

        html += '</div>';
        repliesSection.innerHTML = html;

    } catch (error) {
        repliesSection.innerHTML = '<h3 style="margin-bottom: 15px;">답글</h3><p style="color: red;">답글 로딩 실패</p>';
    }
}

// Load Reddit comments
async function loadRedditComments(postId) {
    const commentsSection = document.getElementById('comments-section');

    // Show loading state
    commentsSection.innerHTML = '<h3 style="margin-bottom: 15px;">댓글 로딩 중...</h3>';

    try {
        const response = await fetch(`${API_BASE}/api/reddit/comments/${postId}`);
        const data = await response.json();
        const comments = data.comments;

        if (comments.length === 0) {
            commentsSection.innerHTML = '<h3 style="margin-bottom: 15px;">댓글</h3><p style="color: #999; font-style: italic;">댓글이 없습니다.</p>';
            return;
        }

        // Build comment tree
        const commentTree = buildCommentTree(comments);

        let html = `<h3 style="margin-bottom: 15px;">댓글 (${comments.length})</h3>`;
        html += '<div class="comments-container">';
        html += renderCommentTree(commentTree);
        html += '</div>';

        commentsSection.innerHTML = html;

    } catch (error) {
        commentsSection.innerHTML = '<h3 style="margin-bottom: 15px;">댓글</h3><p style="color: red;">댓글 로딩 실패</p>';
    }
}

// Build comment tree structure
function buildCommentTree(comments) {
    const commentMap = {};
    const tree = [];

    // Create map of all comments
    comments.forEach(comment => {
        commentMap[comment.comment_id] = { ...comment, children: [] };
    });

    // Build tree structure
    comments.forEach(comment => {
        const commentNode = commentMap[comment.comment_id];
        const parentId = comment.parent_id;

        // If parent is the post itself or parent not found, add to root
        if (!commentMap[parentId]) {
            tree.push(commentNode);
        } else {
            // Add as child to parent
            commentMap[parentId].children.push(commentNode);
        }
    });

    return tree;
}

// Render comment tree
function renderCommentTree(comments, depth = 0) {
    let html = '';

    comments.forEach(comment => {
        const marginLeft = depth * 20;
        const hasChildren = comment.children && comment.children.length > 0;
        const commentId = `comment-${comment.comment_id}`;
        const repliesId = `replies-${comment.comment_id}`;

        html += `
            <div class="comment-item" style="margin-left: ${marginLeft}px; border-left: ${depth > 0 ? '2px solid #e0e0e0' : 'none'}; padding-left: ${depth > 0 ? '10px' : '0'};">
                <div class="comment-header">
                    <span class="comment-author">u/${escapeHtml(comment.author)}</span>
                    <span class="comment-meta">⬆️ ${comment.score} • ${formatDate(comment.posted_date)}</span>
                </div>
                <div class="comment-content">${escapeHtml(comment.content)}</div>
                ${hasChildren ? `
                    <button class="show-replies-btn" onclick="toggleReplies('${repliesId}', this)" style="margin-top: 8px;">
                        답글 ${comment.children.length}개 보기 ▼
                    </button>
                    <div id="${repliesId}" class="replies-container" style="display: none;">
                        ${renderCommentTree(comment.children, depth + 1)}
                    </div>
                ` : ''}
            </div>
        `;
    });

    return html;
}

// Toggle replies visibility
function toggleReplies(repliesId, button) {
    const repliesContainer = document.getElementById(repliesId);
    if (repliesContainer.style.display === 'none') {
        repliesContainer.style.display = 'block';
        button.textContent = button.textContent.replace('보기 ▼', '숨기기 ▲');
    } else {
        repliesContainer.style.display = 'none';
        button.textContent = button.textContent.replace('숨기기 ▲', '보기 ▼');
    }
}

// Render pagination
function renderPagination(currentPage, totalPages) {
    const pagination = document.getElementById('pagination');
    pagination.innerHTML = '';
    pagination.style.display = 'flex';

    // Previous button
    const prevBtn = document.createElement('button');
    prevBtn.textContent = '← 이전';
    prevBtn.disabled = currentPage === 1;
    prevBtn.addEventListener('click', () => loadData(currentPage - 1));
    pagination.appendChild(prevBtn);

    // Page info
    const pageInfo = document.createElement('span');
    pageInfo.textContent = `${currentPage} / ${totalPages}`;
    pageInfo.style.padding = '8px 15px';
    pageInfo.style.display = 'flex';
    pageInfo.style.alignItems = 'center';
    pagination.appendChild(pageInfo);

    // Next button
    const nextBtn = document.createElement('button');
    nextBtn.textContent = '다음 →';
    nextBtn.disabled = currentPage === totalPages;
    nextBtn.addEventListener('click', () => loadData(currentPage + 1));
    pagination.appendChild(nextBtn);
}

// Utility functions
function formatDate(dateStr) {
    if (!dateStr) return 'N/A';
    const date = new Date(dateStr);
    return date.toLocaleString('ko-KR', {
        year: 'numeric',
        month: '2-digit',
        day: '2-digit',
        hour: '2-digit',
        minute: '2-digit'
    });
}

function truncate(str, maxLength) {
    if (!str) return '';
    return str.length > maxLength ? str.substring(0, maxLength) + '...' : str;
}

function escapeHtml(text) {
    if (!text) return '';
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
