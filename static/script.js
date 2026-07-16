document.addEventListener('DOMContentLoaded', function() {
    const chatHistory = document.getElementById('chatHistory');
    const questionForm = document.getElementById('questionForm');
    const questionInput = document.getElementById('questionInput');
    const loadingIndicator = document.getElementById('loadingIndicator');
    const clearHistoryBtn = document.getElementById('clearHistoryBtn');

    // 初始化知识图谱和历史记录
    let knowledgeGraphChart = null;
    let chatHistoryData = [];

    initializeKnowledgeGraph();
    loadChatHistory();
    loadQueryHistory();

    // 初始化知识图谱
    function initializeKnowledgeGraph() {
        const chartDom = document.getElementById('knowledgeGraph');
        if (chartDom) {
            knowledgeGraphChart = echarts.init(chartDom);

            const initialOption = {
                title: {
                    text: '故障知识图谱',
                    left: 'center',
                    textStyle: {
                        fontSize: 16,
                        fontWeight: 'bold',
                        color: '#2c3e50'
                    },
                    top: 10
                },
                tooltip: {
                    trigger: 'item',
                    formatter: function(params) {
                        if (params.dataType === 'node') {
                            return `${params.name}<br/>类别: ${params.data.category}`;
                        }
                        return params.name;
                    }
                },
                animationDuration: 1500,
                animationEasingUpdate: 'quinticInOut',
                series: [{
                    type: 'graph',
                    layout: 'force',
                    force: {
                        repulsion: 150,
                        edgeLength: 120,
                        gravity: 0.1
                    },
                    data: [],
                    links: [],
                    categories: [
                        { name: '问题', itemStyle: { color: '#2196f3' } },
                        { name: '故障现象', itemStyle: { color: '#f44336' } },
                        { name: '故障原因', itemStyle: { color: '#ff9800' } },
                        { name: '解决方案', itemStyle: { color: '#4caf50' } },
                        { name: '零部件', itemStyle: { color: '#9c27b0' } }
                    ],
                    roam: true,
                    label: {
                        show: true,
                        position: 'right',
                        formatter: '{b}',
                        fontSize: 11,
                        color: '#333'
                    },
                    lineStyle: {
                        color: 'source',
                        curveness: 0.2
                    },
                    emphasis: {
                        focus: 'adjacency',
                        lineStyle: {
                            width: 4
                        }
                    },
                    draggable: true
                }]
            };

            knowledgeGraphChart.setOption(initialOption);

            window.addEventListener('resize', function() {
                knowledgeGraphChart.resize();
            });
        }
    }

    // 提交问题表单
    questionForm.addEventListener('submit', async function(e) {
        e.preventDefault();

        const question = questionInput.value.trim();
        if (!question) return;

        // 添加用户问题到聊天历史
        addUserMessage(question);

        // 清空输入框
        questionInput.value = '';

        // 显示加载指示器
        loadingIndicator.style.display = 'block';

        try {
            // 发送请求到后端
            const response = await fetch('/ask', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({ question: question })
            });

            const data = await response.json();

            if (response.ok) {
                // 添加机器人回复到聊天历史
                addBotMessage(data);

                // 更新知识图谱（如果有相关数据）
                if (data.entities && data.entities.length > 0) {
                    updateKnowledgeGraph(data.entities, data.intent, data.answer);
                }

                // 保存到历史记录
                saveToHistory(question, data);

            } else {
                // 显示错误信息
                addErrorMessage(data.error || '发生未知错误');
            }
        } catch (error) {
            console.error('Error:', error);
            addErrorMessage('网络错误，请稍后重试');
        } finally {
            // 隐藏加载指示器
            loadingIndicator.style.display = 'none';

            // 滚动到聊天底部
            chatHistory.scrollTop = chatHistory.scrollHeight;
        }
    });

    // 快速问题功能
    window.quickQuestion = function(question) {
        questionInput.value = question;
        questionForm.dispatchEvent(new Event('submit'));
    }

    // 添加用户消息到聊天历史
    function addUserMessage(question) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message user-message';
        messageDiv.innerHTML = `
            <div class="message-header">
                <span>您</span>
                <span>${getCurrentTime()}</span>
            </div>
            <div class="message-content">
                <p>${escapeHtml(question)}</p>
            </div>
        `;
        chatHistory.appendChild(messageDiv);

        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // 添加机器人消息到聊天历史 - 增强版（支持富文本）
    function addBotMessage(data) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot-message';

        let entitiesHtml = '';
        if (data.entities && data.entities.length > 0) {
            const entitiesList = data.entities.map(e => `${e.text}(${e.type})`).join(', ');
            entitiesHtml = `<div class="entities"><strong>识别实体:</strong> ${entitiesList}</div>`;
        }

        let intentHtml = '';
        if (data.intent) {
            intentHtml = `<div class="intent"><strong>问题类型:</strong> ${data.intent}</div>`;
        }

        const confidenceHtml = data.confidence !== undefined ?
            `<div class="confidence">置信度: ${(data.confidence * 100).toFixed(1)}%</div>` : '';

        // 富文本答案格式化
        const formattedAnswer = formatRichAnswer(data.answer);

        messageDiv.innerHTML = `
            <div class="message-header">
                <span>CNC诊断助手</span>
                <span>${getCurrentTime()}</span>
            </div>
            <div class="message-content">
                <div class="rich-answer">${formattedAnswer}</div>
                ${entitiesHtml}
                ${intentHtml}
                ${confidenceHtml}
            </div>
        `;
        chatHistory.appendChild(messageDiv);

        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // 获取当前时间
    function getCurrentTime() {
        const now = new Date();
        return `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}:${now.getSeconds().toString().padStart(2, '0')}`;
    }

    // 富文本答案格式化函数
    function formatRichAnswer(answer) {
        if (!answer) return '<p>未找到相关答案</p>';

        // 简单的规则引擎，根据内容特征进行格式化
        let formatted = escapeHtml(answer);

        // 处理换行
        formatted = formatted.replace(/\n/g, '<br>');

        // 1. 步骤 (格式化步骤列表)
        formatted = formatted.replace(/(步骤\s*\d+[:：]|\d+\.\s*|第[一二三四五六七八九十]+步[:：])/g,
            '<div class="answer-section answer-steps"><h4>$1</h4><ul>');

        // 2. 原因分析 (修复：匹配完整词组)
        // 匹配：原因、故障原因、可能原因
        formatted = formatted.replace(/(原因|故障原因|可能原因|分析)[:：]/g,
            '</ul></div><div class="answer-section answer-causes"><h4>$1</h4><ul>');

        // 3. 解决方案 (修复：匹配完整词组)
        // 匹配：解决方案、解决措施、处理方法、排除方法
        formatted = formatted.replace(/(解决方案|解决措施|处理方法|排除方法)[:：]/g,
            '</ul></div><div class="answer-section answer-solutions"><h4>$1</h4><ul>');

        // 4. 警告与相关报警 (修复：匹配完整词组，并加入"相关报警")
        // 匹配：注意、警告、提醒、相关报警
        formatted = formatted.replace(/(注意|警告|提醒|相关报警)[:：]/g,
            '</ul></div><div class="answer-section answer-warnings"><h4>$1</h4><ul>');

        // 闭合最后的列表
        if (formatted.includes('<ul>')) {
            formatted += '</ul></div>';
        }

        // 处理多个段落
        formatted = formatted.replace(/(<br>\s*){2,}/g, '</div><div class="answer-section">');

        return formatted;
    }

    // 更新知识图谱
    function updateKnowledgeGraph(entities, intent, answer) {
        if (!knowledgeGraphChart || !entities) return;

        const nodes = [];
        const links = [];

        // 添加中心节点（当前意图）
        nodes.push({
            id: 'center',
            name: intent || '当前问题',
            category: 0,
            symbolSize: 60,
            itemStyle: {
                color: '#2196f3'
            }
        });

        // 添加实体节点
        entities.forEach((entity, index) => {
            nodes.push({
                id: `entity_${index}`,
                name: entity.text,
                category: getEntityCategory(entity.type),
                symbolSize: 40
            });

            // 添加连接到中心节点
            links.push({
                source: 'center',
                target: `entity_${index}`,
                value: entity.type
            });
        });

        // 解析答案内容，提取更多相关实体
        if (answer) {
            // 提取可能的零部件、原因、解决方案等信息
            const relatedEntities = extractRelatedEntities(answer);
            
            // 添加相关实体节点
            relatedEntities.forEach((entity, index) => {
                const nodeId = `related_${index}`;
                nodes.push({
                    id: nodeId,
                    name: entity.text,
                    category: getEntityCategory(entity.type),
                    symbolSize: 30
                });

                // 连接到相关实体
                links.push({
                    source: 'center',
                    target: nodeId,
                    value: entity.type
                });
            });
        }

        const option = {
            series: [{
                data: nodes,
                links: links
            }]
        };

        knowledgeGraphChart.setOption(option);
    }

    // 从答案中提取相关实体
    function extractRelatedEntities(answer) {
        const entities = [];
        
        // 匹配可能的零部件名称
        const componentRegex = /[A-Za-z0-9_-]+[电机轴泵阀灯]\w*/g;
        const components = answer.match(componentRegex) || [];
        components.forEach(comp => {
            if (comp.length > 1 && !entities.find(e => e.text === comp)) {
                entities.push({
                    text: comp,
                    type: 'COMPONENT'
                });
            }
        });

        // 匹配可能的原因关键词
        const causeKeywords = ['磨损', '损坏', '故障', '失效', '松动', '老化', '过载', '短路'];
        causeKeywords.forEach(keyword => {
            if (answer.includes(keyword) && !entities.find(e => e.text === keyword)) {
                entities.push({
                    text: keyword,
                    type: 'CAUSE'
                });
            }
        });

        // 匹配可能的解决方案关键词
        const solutionKeywords = ['更换', '调整', '清洁', '润滑', '紧固', '重启', '重置'];
        solutionKeywords.forEach(keyword => {
            if (answer.includes(keyword) && !entities.find(e => e.text === keyword)) {
                entities.push({
                    text: keyword,
                    type: 'SOLUTION'
                });
            }
        });

        return entities;
    }

    // 根据实体类型获取分类
    function getEntityCategory(entityType) {
        const categoryMap = {
            'SYMPTOM': 1,      // 故障现象
            'CAUSE': 2,        // 故障原因
            'SOLUTION': 3,     // 解决方案
            'COMPONENT': 4,    // 零部件
            'PARAMETER': 4     // 参数（归类为零部件）
        };
        return categoryMap[entityType] || 1;
    }

    // 保存到历史记录
    function saveToHistory(question, data) {
        const historyItem = {
            id: Date.now(),
            question: question,
            answer: data.answer,
            entities: data.entities || [],
            intent: data.intent || 'unknown',
            confidence: data.confidence || 0,
            timestamp: new Date().toISOString()
        };

        chatHistoryData.unshift(historyItem);

        // 只保留最近20条记录
        if (chatHistoryData.length > 20) {
            chatHistoryData = chatHistoryData.slice(0, 20);
        }

        // 保存到localStorage
        localStorage.setItem('cncChatHistory', JSON.stringify(chatHistoryData));

        // 更新历史记录显示
        updateHistoryDisplay();
    }

    // 加载聊天历史
    function loadChatHistory() {
        const saved = localStorage.getItem('cncChatHistory');
        if (saved) {
            try {
                chatHistoryData = JSON.parse(saved);
            } catch (e) {
                console.error('Failed to load chat history:', e);
                chatHistoryData = [];
            }
        }
    }

    // 加载查询历史显示
    function loadQueryHistory() {
        updateHistoryDisplay();
    }

    // 更新历史记录显示
    function updateHistoryDisplay() {
        const historyList = document.getElementById('historyList');
        if (!historyList) return;

        const recentHistory = chatHistoryData.slice(0, 5); // 显示最近5条

        if (recentHistory.length === 0) {
            historyList.innerHTML = '<div style="text-align: center; color: #666; padding: 20px;">暂无历史记录</div>';
            return;
        }

        historyList.innerHTML = recentHistory.map(item => `
            <div class="history-item" onclick="loadHistoryItem('${item.id}')">
                <div class="history-question">${escapeHtml(item.question)}</div>
                <div class="history-time">${formatTime(item.timestamp)}</div>
                <div class="history-answer-preview">${escapeHtml(item.answer.substring(0, 50))}...</div>
            </div>
        `).join('');
    }

    // 加载历史记录项到聊天窗口
    window.loadHistoryItem = function(historyId) {
        const item = chatHistoryData.find(h => h.id == historyId);
        if (item) {
            // 清空当前聊天（保留欢迎消息）
            const welcomeMsg = chatHistory.querySelector('.bot-message');
            chatHistory.innerHTML = '';
            if (welcomeMsg) {
                chatHistory.appendChild(welcomeMsg.cloneNode(true));
            }

            // 添加历史记录到聊天
            addUserMessage(item.question);

            const mockData = {
                answer: item.answer,
                entities: item.entities,
                intent: item.intent,
                confidence: item.confidence
            };
            addBotMessage(mockData);
        }
    }

    // 显示详细历史记录模态框
    window.showHistoryModal = function() {
        const modal = document.getElementById('historyModal');
        const detailedHistory = document.getElementById('detailedHistory');

        if (chatHistoryData.length === 0) {
            detailedHistory.innerHTML = '<div style="text-align: center; padding: 30px; color: #666;">暂无历史记录</div>';
        } else {
            detailedHistory.innerHTML = chatHistoryData.map(item => `
                <div class="history-item" style="margin-bottom: 15px; padding: 15px; border: 1px solid #ddd; border-radius: 5px;">
                    <div class="history-question" style="font-weight: bold; margin-bottom: 8px;">${escapeHtml(item.question)}</div>
                    <div class="rich-answer" style="margin-bottom: 8px;">${formatRichAnswer(item.answer)}</div>
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <div class="history-time" style="font-size: 0.8rem; color: #666;">${formatTime(item.timestamp)}</div>
                        <button onclick="loadHistoryItem('${item.id}')" style="padding: 4px 8px; background: #2196f3; color: white; border: none; border-radius: 3px; cursor: pointer; font-size: 0.8rem;">查看详情</button>
                    </div>
                </div>
            `).join('');
        }

        modal.style.display = 'block';
    }

    // 关闭历史记录模态框
    window.closeHistoryModal = function() {
        document.getElementById('historyModal').style.display = 'none';
    }

    // 清空历史记录
    if (clearHistoryBtn) {
        clearHistoryBtn.addEventListener('click', function() {
            if (confirm('确定要清空所有历史记录吗？')) {
                chatHistoryData = [];
                localStorage.removeItem('cncChatHistory');
                updateHistoryDisplay();
            }
        });
    }

    // 添加错误消息到聊天历史
    function addErrorMessage(error) {
        const messageDiv = document.createElement('div');
        messageDiv.className = 'message bot-message';
        messageDiv.innerHTML = `
            <div class="message-header">
                <span>CNC诊断助手</span>
                <span>${getCurrentTime()}</span>
            </div>
            <div class="message-content">
                <p style="color: #f44336;">错误: ${escapeHtml(error)}</p>
            </div>
        `;
        chatHistory.appendChild(messageDiv);

        chatHistory.scrollTop = chatHistory.scrollHeight;
    }

    // 工具函数
    function escapeHtml(text) {
        if (!text) return '';
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, function(m) { return map[m]; });
    }

    function formatTime(timestamp) {
        const date = new Date(timestamp);
        const now = new Date();
        const diffMs = now - date;
        const diffMins = Math.floor(diffMs / 60000);
        const diffHours = Math.floor(diffMs / 3600000);
        const diffDays = Math.floor(diffMs / 86400000);

        if (diffMins < 1) return '刚刚';
        if (diffMins < 60) return `${diffMins}分钟前`;
        if (diffHours < 24) return `${diffHours}小时前`;
        if (diffDays < 7) return `${diffDays}天前`;

        return date.toLocaleDateString('zh-CN');
    }

    // 点击模态框外部关闭
    window.onclick = function(event) {
        const modal = document.getElementById('historyModal');
        if (event.target === modal) {
            closeHistoryModal();
        }
    }

    // 添加查看全部历史记录按钮的事件
    const historyPanel = document.querySelector('.history-panel .panel-section');
    const viewAllBtn = document.createElement('button');
    viewAllBtn.textContent = '查看全部历史';
    viewAllBtn.type = 'button';
    viewAllBtn.className = 'clear-history-btn';
    viewAllBtn.style.marginTop = '10px';
    viewAllBtn.onclick = showHistoryModal;
    historyPanel.appendChild(viewAllBtn);
});