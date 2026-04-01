<template>
  <div class="app-shell">
    <header class="top-bar">
      <div class="top-bar__left">
        <div class="brand-dot"></div>
        <div>
          <p class="brand-title">脑卒中康复助手</p>
          <p class="brand-subtitle">Stroke Rehab Companion</p>
        </div>
      </div>
      <div class="top-bar__right">{{ currentTimeText }}</div>
    </header>

    <main class="page-content">
      <!-- 首页 -->
      <section v-if="activeTab === '首页'" class="page">
        <template v-if="homeView === 'dashboard'">
          <div class="hero-card">
            <div>
              <p class="hero-greeting">你好，{{ userProfile.username }}</p>
              <h1 class="hero-title">今天是复健第 {{ rehabDays }} 天</h1>
              <p class="hero-desc">稳定训练，逐步恢复步态控制能力。</p>
            </div>
            <button class="hero-checkin" :class="{ done: isCheckedIn }" @click="handleCheckIn">
              <i v-if="isCheckedIn" class="fas fa-check-circle"></i>
              {{ isCheckedIn ? '已打卡' : '今日打卡' }}
            </button>
          </div>

          <div class="stats-grid">
            <div class="stat-card stat-card--blue">
              <p>最近评分</p>
              <h3>{{ latestScore }}<span>分</span></h3>
            </div>
            <div class="stat-card stat-card--green">
              <p>平均完成度</p>
              <h3>{{ progressPercent }}<span>%</span></h3>
            </div>
          </div>

          <div class="card">
            <div class="card__head">
              <h3>训练趋势</h3>
              <span>近 7 次（点击圆点查看分数）</span>
            </div>
            <div class="chart-wrap line-chart">
              <svg class="line-chart__svg" viewBox="0 0 100 40" preserveAspectRatio="xMidYMid meet">
                <line x1="0" y1="34" x2="100" y2="34" class="line-chart__axis" />
                <polyline v-if="chartPolyline" :points="chartPolyline" class="line-chart__path" />
                <g v-for="(point, index) in chartPoints" :key="point.x">
                  <circle
                    :cx="point.x"
                    :cy="point.y"
                    r="3.6"
                    class="line-chart__point-hit"
                    @click="selectChartPoint(index)"
                  />
                  <circle
                    :cx="point.x"
                    :cy="point.y"
                    r="1.6"
                    :class="['line-chart__point', selectedChartPointIndex === index ? 'is-active' : '']"
                    @click="selectChartPoint(index)"
                  />
                </g>

                <text
                  v-if="selectedChartPoint"
                  :x="selectedTooltipX"
                  :y="selectedTooltipY"
                  text-anchor="middle"
                  class="line-chart__tooltip-text"
                >{{ selectedChartPoint.score }}分</text>

                <text
                  v-for="slot in chartSlots"
                  :key="slot.label"
                  :x="slot.x"
                  y="39"
                  text-anchor="middle"
                  class="line-chart__label"
                >{{ slot.label }}</text>
              </svg>
            </div>
          </div>

          <div class="card">
            <div class="card__head">
              <h3>历史训练</h3>
              <button class="link-btn" @click="goReportList">查看全部</button>
            </div>
            <div class="history-list">
              <article
                v-for="item in previewHistory"
                :key="item.id"
                class="history-item history-item--clickable"
                @click="openReport(item)"
              >
                <div>
                  <p class="history-time">{{ item.date }}</p>
                  <p class="history-level">偏瘫等级：{{ item.level }}</p>
                </div>
                <strong>{{ item.score }}分</strong>
              </article>
            </div>
          </div>

          <button class="floating-btn" @click="goAssessment">
            <i class="fas fa-clipboard-list"></i>
            <span>康复自评</span>
          </button>
        </template>

        <template v-else-if="homeView === 'list'">
          <div class="card report-header">
            <button class="back-link" @click="homeView = 'dashboard'"><i class="fas fa-arrow-left"></i> 返回首页</button>
            <h3>全部步态报告</h3>
            <p>共 {{ mockHistory.length }} 份</p>
          </div>
          <div class="history-list">
            <article
              v-for="item in mockHistory"
              :key="item.id"
              class="history-item history-item--clickable"
              @click="openReport(item)"
            >
              <div>
                <p class="history-time">{{ item.date }}</p>
                <p class="history-level">偏瘫等级：{{ item.level }}</p>
              </div>
              <strong>{{ item.score }}分</strong>
            </article>
          </div>
        </template>

        <template v-else-if="homeView === 'detail' && selectedReport">
          <div class="card report-header">
            <button class="back-link" @click="homeView = 'list'"><i class="fas fa-arrow-left"></i> 返回报告列表</button>
            <h3>步态报告详情</h3>
            <p>{{ selectedReport.date }}</p>
          </div>
          <div class="card report-detail-grid">
            <div>
              <p class="detail-label">综合评分</p>
              <p class="detail-value">{{ selectedReport.score }} 分</p>
            </div>
            <div>
              <p class="detail-label">偏瘫等级</p>
              <p class="detail-value">{{ selectedReport.level }}</p>
            </div>
          </div>
          <div class="card">
            <div class="card__head"><h3>治疗建议</h3></div>
            <p class="detail-text">{{ selectedReport.recommendation }}</p>
          </div>
          <div class="card">
            <div class="card__head"><h3>步态备注</h3></div>
            <p class="detail-text">{{ selectedReport.note }}</p>
          </div>
        </template>

        <template v-else-if="homeView === 'assessment'">
          <div class="card report-header">
            <button class="back-link" @click="homeView = 'dashboard'"><i class="fas fa-arrow-left"></i> 返回首页</button>
            <h3>康复自评问卷</h3>
            <p>请根据近 3 天状态选择</p>
          </div>

          <div class="card assessment-card" v-for="question in assessmentQuestions" :key="question.id">
            <p class="assessment-q">{{ question.title }}</p>
            <div class="assessment-options">
              <button
                v-for="option in question.options"
                :key="option.value"
                class="assessment-option"
                :class="{ active: assessmentAnswers[question.id] === option.value }"
                @click="setAssessmentAnswer(question.id, option.value)"
              >
                {{ option.label }}
              </button>
            </div>
          </div>

          <div class="card assessment-result" v-if="assessmentDone">
            <div class="card__head">
              <h3>自评结果</h3>
              <span>{{ assessmentTotal }} 分</span>
            </div>
            <p class="detail-text">{{ assessmentSuggestion }}</p>
          </div>

          <button class="btn btn-primary assessment-submit" @click="submitAssessment">提交自评</button>
        </template>
      </section>

      <!-- 康复训练 -->
      <section v-else-if="activeTab === '康复训练'" class="page page--camera">
        <div class="camera-sim">
          <i class="fas fa-video"></i>
          <p>原生相机预览区域</p>
        </div>

        <div class="camera-overlay">
          <div class="stream-status">
            <div class="stream-status__left">
              <span :class="['status-dot', isTraining ? 'is-live' : 'is-idle']"></span>
              <span>{{ connectionStatusText }}</span>
            </div>
            <span v-if="isTraining">5 FPS</span>
          </div>

          <div class="score-panel" v-if="isTraining">
            <p class="assist-title">侧方采集中</p>
            <h2>采集中</h2>
            <p class="feedback">请根据电脑端提示进行康复动作，手机端仅负责视频采集与传输。</p>
            <p class="assist-tip">{{ trainingHint }}</p>
          </div>

          <div class="camera-actions camera-actions--preview-bottom">
            <button v-if="!isTraining" class="btn btn-primary" @click="startTraining">
              <i class="fas fa-play"></i> 开始康复训练
            </button>
            <button v-else class="btn btn-danger" @click="stopTraining">
              <i class="fas fa-stop"></i> 结束训练
            </button>
          </div>
        </div>
      </section>

      <!-- AI陪聊 -->
      <section v-else-if="activeTab === 'AI陪聊'" class="page page--chat">
        <div class="chat-head">
          <div class="chat-head__left">
            <button @click="showConversationList = !showConversationList">
              <i class="fas fa-bars"></i>
            </button>
            <h3>卒中偏瘫康复AI助手</h3>
          </div>
          <button @click="createNewConversation"><i class="fas fa-plus-circle"></i></button>
        </div>

        <div v-if="showConversationList" class="conversation-list">
          <button class="new-conversation" @click="createNewConversation">
            <i class="fas fa-plus"></i> 新建会话
          </button>
          <article
            v-for="conversation in conversations"
            :key="conversation.id"
            class="conversation-item"
            @click="switchConversation(conversation.id)"
          >
            <div class="conversation-item__main">
              <h4>{{ conversation.title }}</h4>
              <p>{{ new Date(conversation.lastUpdated).toLocaleString() }}</p>
            </div>
            <button
              class="conversation-delete"
              title="删除会话"
              @click.stop="deleteConversation(conversation.id)"
            >
              <i class="fas fa-trash-alt"></i>
            </button>
          </article>
        </div>

        <div v-else ref="chatContainer" class="chat-stream">
          <div
            v-for="msg in messages"
            :key="msg.id"
            :class="['bubble-row', msg.role === 'user' ? 'is-user' : 'is-assistant']"
          >
            <div v-if="msg.role === 'assistant'" class="avatar"><i class="fas fa-robot"></i></div>
            <div :class="['bubble', msg.role === 'user' ? 'bubble--user' : 'bubble--assistant']">
              <div v-if="msg.role === 'assistant'" class="markdown-content" v-html="msg.content"></div>
              <div v-else>{{ msg.content }}</div>
            </div>
          </div>

          <div v-if="isThinking" class="bubble-row is-assistant">
            <div class="avatar"><i class="fas fa-robot"></i></div>
            <div class="bubble bubble--assistant bubble--thinking">
              <span></span><span></span><span></span>
            </div>
          </div>
        </div>

        <div v-if="!showConversationList" class="chat-input">
          <button class="mic-btn"><i class="fas fa-microphone"></i></button>
          <input
            v-model="inputValue"
            type="text"
            placeholder="输入康复相关问题..."
            @keyup.enter="handleSend"
          >
          <button class="send-btn" @click="handleSend"><i class="fas fa-paper-plane"></i></button>
        </div>
      </section>

      <!-- 我的 -->
      <section v-else class="page">
        <template v-if="myView === 'main'">
          <div class="profile-card">
            <div class="profile-avatar"><i class="fas fa-user"></i></div>
            <div>
              <h3>{{ userProfile.username }}</h3>
              <p>{{ userProfile.side_affected }}偏瘫 | 发病日期 {{ userProfile.stroke_date }}</p>
            </div>
          </div>

          <div class="card">
            <article
              v-for="item in menuItems"
              :key="item.key"
              class="menu-row menu-row--clickable"
              @click="openMySubPage(item.key)"
            >
              <div>
                <i :class="['fas', item.icon]"></i>
                <span>{{ item.text }}</span>
              </div>
              <div>
                <small v-if="item.info">{{ item.info }}</small>
                <i class="fas fa-chevron-right"></i>
              </div>
            </article>
          </div>

          <button class="btn btn-logout">退出登录</button>
        </template>

        <template v-else-if="myView === 'editProfile'">
          <div class="card report-header subpage-header">
            <button class="back-link" @click="backMyMain"><i class="fas fa-arrow-left"></i> 返回我的</button>
            <h3>修改个人资料</h3>
            <p>更新基础康复信息</p>
          </div>

          <div class="card form-card enhanced-form-card">
            <div class="form-group">
              <label class="form-label">姓名</label>
              <input v-model="editProfileForm.username" class="form-input" type="text" placeholder="请输入姓名">
            </div>

            <div class="form-group">
              <label class="form-label">患侧</label>
              <select v-model="editProfileForm.side_affected" class="form-input">
                <option value="左侧">左侧</option>
                <option value="右侧">右侧</option>
                <option value="双侧">双侧</option>
              </select>
            </div>

            <div class="form-group">
              <label class="form-label">发病日期</label>
              <input v-model="editProfileForm.stroke_date" class="form-input" type="date">
            </div>

            <button class="btn btn-primary form-submit" @click="saveProfile">保存资料</button>
          </div>
        </template>

        <template v-else-if="myView === 'trainingSettings'">
          <div class="card report-header subpage-header">
            <button class="back-link" @click="backMyMain"><i class="fas fa-arrow-left"></i> 返回我的</button>
            <h3>训练参数设置</h3>
            <p>调整图像采集配置</p>
          </div>

          <div class="card form-card enhanced-form-card">
            <div class="form-group">
              <label class="form-label">上传分辨率</label>
              <select v-model="trainingSettings.resolution" class="form-input">
                <option value="640x360">640 x 360（流畅）</option>
                <option value="1280x720">1280 x 720（清晰）</option>
                <option value="1920x1080">1920 x 1080（高清）</option>
              </select>
            </div>

            <div class="form-group slider-group">
              <label class="form-label">采集帧率（FPS）</label>
              <input v-model.number="trainingSettings.fps" class="form-slider" type="range" min="1" max="10" step="1">
              <p class="setting-value">当前：{{ trainingSettings.fps }} FPS</p>
            </div>

            <div class="form-group slider-group">
              <label class="form-label">画面压缩质量</label>
              <input v-model.number="trainingSettings.quality" class="form-slider" type="range" min="40" max="95" step="5">
              <p class="setting-value">当前：{{ trainingSettings.quality }}%</p>
            </div>

            <button class="btn btn-primary form-submit" @click="saveTrainingSettings">保存设置</button>
          </div>
        </template>

        <template v-else-if="myView === 'notifications'">
          <div class="card report-header subpage-header">
            <button class="back-link" @click="backMyMain"><i class="fas fa-arrow-left"></i> 返回我的</button>
            <h3>消息通知</h3>
            <p>管理提醒策略</p>
          </div>

          <div class="card form-card enhanced-form-card">
            <div class="switch-row">
              <span>训练提醒</span>
              <label class="ios-switch">
                <input v-model="notificationSettings.trainingReminder" type="checkbox" @change="saveNotificationSettings">
                <span class="ios-slider"></span>
              </label>
            </div>
            <div class="switch-row">
              <span>评估结果提醒</span>
              <label class="ios-switch">
                <input v-model="notificationSettings.reportReminder" type="checkbox" @change="saveNotificationSettings">
                <span class="ios-slider"></span>
              </label>
            </div>
            <div class="switch-row">
              <span>系统公告</span>
              <label class="ios-switch">
                <input v-model="notificationSettings.systemNotice" type="checkbox" @change="saveNotificationSettings">
                <span class="ios-slider"></span>
              </label>
            </div>
          </div>
        </template>

        <template v-else-if="myView === 'about'">
          <div class="card report-header subpage-header">
            <button class="back-link" @click="backMyMain"><i class="fas fa-arrow-left"></i> 返回我的</button>
            <h3>关于我们</h3>
            <p>产品信息</p>
          </div>

          <div class="card form-card enhanced-form-card about-card">
            <div class="about-logo"><i class="fas fa-heartbeat"></i></div>
            <p class="about-title">卒中偏瘫康复助手 v1.0.0</p>
            <p class="detail-text">本应用用于辅助康复训练流程管理、训练记录查看及 AI 康复答疑。</p>
            <p class="detail-text">如需医疗决策，请咨询专业医生或康复治疗师。</p>
          </div>
        </template>
      </section>
    </main>

    <nav class="bottom-nav safe-area-bottom">
      <button
        v-for="item in navItems"
        :key="item.name"
        :class="['nav-item', activeTab === item.name ? 'active' : '']"
        @click="activeTab = item.name"
      >
        <i :class="['fas', item.icon]"></i>
        <span>{{ item.name }}</span>
      </button>
    </nav>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue';

const api = {
  async getUserProfile() {
    try {
      const response = await fetch('/api/v1/user/profile');
      return await response.json();
    } catch (error) {
      console.error('获取用户信息失败:', error);
      return {
        id: 1,
        username: '王大爷',
        side_affected: '左侧',
        stroke_date: '2023-09-10',
        created_at: '2023-09-10T00:00:00'
      };
    }
  },

  async getTrainingHistory(limit = 10, offset = 0) {
    try {
      const response = await fetch(`/api/v1/training/history?limit=${limit}&offset=${offset}`);
      return await response.json();
    } catch (error) {
      console.error('获取训练历史失败:', error);
      return [
        { id: 1, date: '2023-10-27 10:30', score: 88, level: '轻度' },
        { id: 2, date: '2023-10-26 15:00', score: 82, level: '轻度' },
        { id: 3, date: '2023-10-25 09:15', score: 75, level: '中度' },
        { id: 4, date: '2023-10-24 16:40', score: 72, level: '中度' },
        { id: 5, date: '2023-10-23 08:50', score: 69, level: '中度' },
      ];
    }
  },

  async getTrainingStats() {
    try {
      const response = await fetch('/api/v1/training/stats');
      const data = await response.json();
      return data.stats;
    } catch (error) {
      console.error('获取训练统计失败:', error);
      return [60, 65, 75, 72, 82, 88, 86];
    }
  },

  async getSettings() {
    try {
      const response = await fetch('/api/v1/settings');
      return await response.json();
    } catch (error) {
      console.error('获取设置失败:', error);
      return {
        training_settings: { resolution: '1280x720', fps: 5, quality: 75 },
        notification_settings: { trainingReminder: true, reportReminder: true, systemNotice: false }
      };
    }
  },

  async updateSettings(payload) {
    try {
      const response = await fetch('/api/v1/settings', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(payload)
      });
      return await response.json();
    } catch (error) {
      console.error('保存设置失败:', error);
      return null;
    }
  },

  async sendChatMessage(content) {
    try {
      const response = await fetch('/api/v1/chat/message', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ content })
      });

      if (!response.ok) {
        throw new Error(`聊天接口响应异常: ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      console.error('发送消息失败:', error);
      throw error;
    }
  },

  async getChatConversations() {
    try {
      const response = await fetch('/api/v1/chat/conversations');
      return await response.json();
    } catch (error) {
      console.error('获取聊天会话失败:', error);
      return [];
    }
  },

  async saveChatConversations(conversations) {
    try {
      const response = await fetch('/api/v1/chat/conversations', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ conversations })
      });
      const data = await response.json();
      return data.conversations || [];
    } catch (error) {
      console.error('保存聊天会话失败:', error);
      return null;
    }
  }
};

class WebSocketManager {
  constructor(url) {
    this.url = url;
    this.socket = null;
    this.isConnected = false;
    this.callbacks = [];
  }

  connect() {
    return new Promise((resolve, reject) => {
      try {
        this.socket = new WebSocket(this.url);
        this.socket.onopen = () => {
          this.isConnected = true;
          resolve();
        };
        this.socket.onmessage = (event) => {
          const data = JSON.parse(event.data);
          this.callbacks.forEach((callback) => callback(data));
        };
        this.socket.onclose = () => {
          this.isConnected = false;
        };
        this.socket.onerror = (error) => {
          reject(error);
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  send(data) {
    if (this.isConnected && this.socket) {
      this.socket.send(JSON.stringify(data));
    }
  }

  onMessage(callback) {
    this.callbacks.push(callback);
  }

  disconnect() {
    if (this.socket) {
      this.socket.close();
    }
  }
}

const activeTab = ref('首页');
const currentTimeText = ref('');
const userProfile = ref({ username: '王大爷', side_affected: '左侧', stroke_date: '2023-09-10' });

const homeView = ref('dashboard'); // dashboard | list | detail | assessment
const selectedReport = ref(null);
const isCheckedIn = ref(false);

const mockHistory = ref([
  {
    id: 1,
    date: '2023-10-27 10:30',
    score: 88,
    level: '轻度',
    recommendation: '继续保持每日步态训练 20 分钟，加入踝背屈与髋稳定练习。',
    note: '患侧摆动期略缩短，站立稳定性良好。'
  },
  {
    id: 2,
    date: '2023-10-26 15:00',
    score: 82,
    level: '轻度',
    recommendation: '训练前增加热身，重点关注步幅对称和躯干控制。',
    note: '中段训练出现轻度躯干代偿，建议降低速度。'
  },
  {
    id: 3,
    date: '2023-10-25 09:15',
    score: 75,
    level: '中度',
    recommendation: '优先进行平衡与重心转移训练，必要时配合助行器。',
    note: '患侧承重时间偏短，步态节律不稳定。'
  },
]);

const navItems = [
  { name: '首页', icon: 'fa-home' },
  { name: '康复训练', icon: 'fa-walking' },
  { name: 'AI陪聊', icon: 'fa-comments' },
  { name: '我的', icon: 'fa-user' },
];

const myView = ref('main'); // main | editProfile | trainingSettings | notifications | about

const menuItems = [
  { key: 'editProfile', icon: 'fa-user-edit', text: '修改个人资料' },
  { key: 'trainingSettings', icon: 'fa-sliders-h', text: '训练参数设置（分辨率/帧率）', info: '5 FPS' },
  { key: 'notifications', icon: 'fa-bell', text: '消息通知' },
  { key: 'about', icon: 'fa-info-circle', text: '关于我们' },
];

const editProfileForm = ref({
  username: '王大爷',
  side_affected: '左侧',
  stroke_date: '2023-09-10'
});

const trainingSettings = ref({
  resolution: '1280x720',
  fps: 5,
  quality: 75
});

const notificationSettings = ref({
  trainingReminder: true,
  reportReminder: true,
  systemNotice: false
});

const wsManager = new WebSocketManager('ws://localhost:8000/api/v1/ws/training/stream');
const status = ref('已连接');
const isTraining = ref(false);
const pcStatus = ref('已连接');
const trainingHint = ref('保持手机固定在侧方，尽量让全身入镜。');
let trainingTimer = null;
let clockTimer = null;

const conversations = ref([]);
const currentConversationId = ref('');
const inputValue = ref('');
const showConversationList = ref(false);
const isThinking = ref(false);
const chatContainer = ref(null);
const chatRequestConfig = ref({
  slowNetworkNoticeMs: 6000
});

const messages = computed(() => {
  const conversation = conversations.value.find((c) => c.id === currentConversationId.value);
  return conversation ? conversation.messages : [];
});

const latestScore = computed(() => mockHistory.value[0]?.score ?? 0);
const progressPercent = computed(() => {
  if (!mockHistory.value.length) return 0;
  const avg = mockHistory.value.reduce((sum, item) => sum + item.score, 0) / mockHistory.value.length;
  return Math.round(avg);
});
const previewHistory = computed(() => mockHistory.value.slice(0, 3));
const selectedChartPointIndex = ref(null);

const chartSlots = computed(() => {
  const step = 100 / 7;
  return Array.from({ length: 7 }, (_, index) => ({
    index,
    label: `${index + 1}`,
    x: Number((index * step + step / 2).toFixed(2))
  }));
});

const chartSeries = computed(() => {
  // 历史列表通常是“最新在前”，折线图改为“最早 -> 最新”从左到右展示
  return mockHistory.value
    .slice(0, 7)
    .reverse()
    .map((item, index) => ({
      id: item.id,
      score: item.score,
      index
    }));
});

const chartPoints = computed(() => {
  if (!chartSeries.value.length) return [];

  const step = 100 / 7;
  return chartSeries.value.map((item) => {
    const x = item.index * step + step / 2;
    const normalizedScore = Math.max(0, Math.min(100, item.score));
    const y = 34 - (normalizedScore / 100) * 28;
    return { x: Number(x.toFixed(2)), y: Number(y.toFixed(2)) };
  });
});

const chartPolyline = computed(() => {
  if (chartPoints.value.length < 2) return '';
  return chartPoints.value.map((point) => `${point.x},${point.y}`).join(' ');
});

const selectedChartPoint = computed(() => {
  if (selectedChartPointIndex.value === null) return null;
  const item = chartSeries.value[selectedChartPointIndex.value];
  if (!item) return null;
  return {
    index: selectedChartPointIndex.value,
    score: item.score
  };
});

const selectedTooltipX = computed(() => {
  if (!selectedChartPoint.value) return 0;
  return chartPoints.value[selectedChartPoint.value.index]?.x ?? 0;
});

const selectedTooltipY = computed(() => {
  if (!selectedChartPoint.value) return 0;
  const rawY = chartPoints.value[selectedChartPoint.value.index]?.y ?? 0;
  // 与圆点保持固定距离，始终位于该点正上方
  return rawY - 4.2;
});

const selectChartPoint = (index) => {
  selectedChartPointIndex.value = index;
};

const rehabDays = computed(() => 5);
const connectionStatusText = computed(() => `电脑端：${pcStatus.value}`);

const persistConversations = async () => {
  const saved = await api.saveChatConversations(conversations.value);
  if (Array.isArray(saved) && saved.length > 0) {
    conversations.value = saved;
    if (!saved.find((c) => c.id === currentConversationId.value)) {
      currentConversationId.value = saved[0].id;
    }
  }
};

const createNewConversation = async () => {
  const newId = Date.now().toString();
  conversations.value.unshift({
    id: newId,
    title: '新对话',
    messages: [{ id: Date.now(), role: 'assistant', content: '您好，我是您的康复助手。有什么可以帮助您？' }],
    lastUpdated: new Date().toISOString()
  });
  currentConversationId.value = newId;
  showConversationList.value = false;
  await persistConversations();
};

const switchConversation = (id) => {
  currentConversationId.value = id;
  showConversationList.value = false;
};

const deleteConversation = async (id) => {
  const index = conversations.value.findIndex((item) => item.id === id);
  if (index === -1) return;

  conversations.value.splice(index, 1);

  if (currentConversationId.value === id) {
    currentConversationId.value = conversations.value[0]?.id || '';
  }

  if (conversations.value.length === 0) {
    await createNewConversation();
    return;
  }

  await persistConversations();
};

const goReportList = () => {
  homeView.value = 'list';
};

const handleCheckIn = () => {
  isCheckedIn.value = true;
};

const openMySubPage = (key) => {
  myView.value = key;
  if (key === 'editProfile') {
    editProfileForm.value = {
      username: userProfile.value.username || '',
      side_affected: userProfile.value.side_affected || '左侧',
      stroke_date: userProfile.value.stroke_date || '2023-09-10'
    };
  }
};

const backMyMain = () => {
  myView.value = 'main';
};

const saveProfile = async () => {
  userProfile.value = {
    ...userProfile.value,
    username: editProfileForm.value.username,
    side_affected: editProfileForm.value.side_affected,
    stroke_date: editProfileForm.value.stroke_date
  };

  try {
    await fetch('/api/v1/user/profile', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(userProfile.value)
    });
  } catch (error) {
    console.error('保存个人资料失败:', error);
  }

  backMyMain();
};

const saveTrainingSettings = async () => {
  const fpsText = `${trainingSettings.value.fps} FPS`;
  const targetItem = menuItems.find((item) => item.key === 'trainingSettings');
  if (targetItem) targetItem.info = fpsText;

  await api.updateSettings({ training_settings: trainingSettings.value });
  backMyMain();
};

const saveNotificationSettings = async () => {
  await api.updateSettings({ notification_settings: notificationSettings.value });
};

const openReport = (report) => {
  selectedReport.value = report;
  homeView.value = 'detail';
};

const goAssessment = () => {
  homeView.value = 'assessment';
};

const assessmentQuestions = ref([
  {
    id: 'balance',
    title: '站立平衡情况',
    options: [
      { label: '稳定', value: 3 },
      { label: '偶有晃动', value: 2 },
      { label: '较不稳定', value: 1 }
    ]
  },
  {
    id: 'pain',
    title: '患侧疼痛/僵硬程度',
    options: [
      { label: '无明显不适', value: 3 },
      { label: '轻度不适', value: 2 },
      { label: '明显不适', value: 1 }
    ]
  },
  {
    id: 'endurance',
    title: '步行耐力',
    options: [
      { label: '可连续行走 15 分钟以上', value: 3 },
      { label: '可连续行走 5-15 分钟', value: 2 },
      { label: '不足 5 分钟', value: 1 }
    ]
  },
  {
    id: 'mood',
    title: '情绪状态',
    options: [
      { label: '积极稳定', value: 3 },
      { label: '偶有焦虑', value: 2 },
      { label: '明显低落', value: 1 }
    ]
  }
]);

const assessmentAnswers = ref({});
const assessmentDone = ref(false);
let assessmentReturnTimer = null;

const assessmentTotal = computed(() => {
  return Object.values(assessmentAnswers.value).reduce((sum, score) => sum + Number(score || 0), 0);
});

const assessmentSuggestion = computed(() => {
  if (!assessmentDone.value) return '';
  if (assessmentTotal.value >= 11) {
    return '状态良好，请保持训练节奏，并注意劳逸结合。';
  }
  if (assessmentTotal.value >= 8) {
    return '状态一般，建议适当降低训练强度，关注疲劳与疼痛情况。';
  }
  return '状态偏弱，建议及时向治疗师反馈，并以安全训练为主。';
});

const setAssessmentAnswer = (id, value) => {
  assessmentAnswers.value = { ...assessmentAnswers.value, [id]: value };
};

const submitAssessment = () => {
  assessmentDone.value = true;

  if (assessmentReturnTimer) {
    clearTimeout(assessmentReturnTimer);
  }

  assessmentReturnTimer = setTimeout(() => {
    homeView.value = 'dashboard';
    assessmentDone.value = false;
  }, 5000);
};

const startTraining = async () => {
  try {
    await wsManager.connect();
    wsManager.onMessage((data) => {
      if (data.type === 'score') {
        trainingHint.value = '采集正常，请继续按电脑端提示训练。';
      }
    });

    isTraining.value = true;
    status.value = '传输中';
    trainingTimer = setInterval(() => {
      wsManager.send({ type: 'frame', timestamp: Date.now(), data: 'base64_string' });
    }, 200);
  } catch (error) {
    console.error('WebSocket连接失败:', error);
    isTraining.value = true;
    status.value = '传输中';
    trainingTimer = setInterval(() => {
      trainingHint.value = Math.random() > 0.5
        ? '采集正常，请继续按电脑端提示训练。'
        : '请保持手机稳定，尽量减少抖动。';
    }, 2000);
  }
};

const stopTraining = () => {
  isTraining.value = false;
  status.value = '已连接';
  trainingHint.value = '训练已结束';
  clearInterval(trainingTimer);
  wsManager.disconnect();
};

const escapeHtml = (str = '') => str
  .replace(/&/g, '&amp;')
  .replace(/</g, '&lt;')
  .replace(/>/g, '&gt;');

const formatInlineMarkdown = (line = '') => {
  return line
    .replace(/`([^`]+)`/g, '<code>$1</code>')
    .replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
    .replace(/\*([^*]+)\*/g, '<em>$1</em>');
};

const parseMarkdown = (text) => {
  if (!text) return '';

  const escaped = escapeHtml(text);
  const lines = escaped.split(/\r?\n/);
  const html = [];

  let inUl = false;
  let inOl = false;
  let inCode = false;

  const closeLists = () => {
    if (inUl) {
      html.push('</ul>');
      inUl = false;
    }
    if (inOl) {
      html.push('</ol>');
      inOl = false;
    }
  };

  const appendToLastLi = (extraText) => {
    for (let i = html.length - 1; i >= 0; i -= 1) {
      if (html[i].startsWith('<li>') && html[i].endsWith('</li>')) {
        html[i] = html[i].replace('</li>', `<br>${formatInlineMarkdown(extraText.trim())}</li>`);
        return true;
      }
    }
    return false;
  };

  for (const rawLine of lines) {
    const line = rawLine.trimEnd();

    if (line.startsWith('```')) {
      closeLists();
      if (!inCode) {
        inCode = true;
        html.push('<pre><code>');
      } else {
        inCode = false;
        html.push('</code></pre>');
      }
      continue;
    }

    if (inCode) {
      html.push(`${line}\n`);
      continue;
    }

    if (!line.trim()) {
      // DeepSeek 常会在有序/无序列表项之间插入空行。
      // 这里不立即关闭列表，避免出现每一项都从 1 重新编号的问题。
      if (inUl || inOl) {
        continue;
      }
      html.push('<p class="md-empty"></p>');
      continue;
    }

    const headingMatch = line.match(/^(#{1,6})\s+(.*)$/);
    if (headingMatch) {
      closeLists();
      const level = headingMatch[1].length;
      const content = formatInlineMarkdown(headingMatch[2]);
      html.push(`<h${level}>${content}</h${level}>`);
      continue;
    }

    const ulMatch = line.match(/^\s*[-*]\s+(.*)$/);
    if (ulMatch) {
      if (inOl) {
        html.push('</ol>');
        inOl = false;
      }
      if (!inUl) {
        inUl = true;
        html.push('<ul>');
      }
      html.push(`<li>${formatInlineMarkdown(ulMatch[1])}</li>`);
      continue;
    }

    const olMatch = line.match(/^\s*\d+\.\s+(.*)$/);
    if (olMatch) {
      if (inUl) {
        html.push('</ul>');
        inUl = false;
      }
      if (!inOl) {
        inOl = true;
        html.push('<ol>');
      }
      html.push(`<li>${formatInlineMarkdown(olMatch[1])}</li>`);
      continue;
    }

    // 列表中的续行文本（DeepSeek 常见：编号行 + 下一行解释）
    if ((inUl || inOl) && appendToLastLi(line)) {
      continue;
    }

    closeLists();
    html.push(`<p>${formatInlineMarkdown(line)}</p>`);
  }

  closeLists();
  if (inCode) html.push('</code></pre>');

  return html.join('');
};

const scrollToBottom = () => {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight;
  }
};

const handleSend = async () => {
  if (!inputValue.value.trim()) return;

  if (!currentConversationId.value || !conversations.value.find((c) => c.id === currentConversationId.value)) {
    await createNewConversation();
  }

  const userMsg = { id: Date.now(), role: 'user', content: inputValue.value };
  const currentConversation = conversations.value.find((c) => c.id === currentConversationId.value);

  if (currentConversation) {
    currentConversation.messages.push(userMsg);
    currentConversation.lastUpdated = new Date().toISOString();
    if (currentConversation.messages.length === 2) {
      currentConversation.title = `${inputValue.value.substring(0, 20)}${inputValue.value.length > 20 ? '...' : ''}`;
    }
    await persistConversations();
  }

  inputValue.value = '';
  setTimeout(scrollToBottom, 80);
  isThinking.value = true;

  let slowNoticeTimer = null;
  try {
    slowNoticeTimer = setTimeout(() => {
      console.warn('AI 回复较慢，继续等待后端响应');
    }, chatRequestConfig.value.slowNetworkNoticeMs);

    const response = await api.sendChatMessage(userMsg.content);
    const activeConversation = conversations.value.find((c) => c.id === currentConversationId.value);
    if (activeConversation) {
      activeConversation.messages.push({
        ...response,
        content: parseMarkdown(response.content)
      });
      activeConversation.lastUpdated = new Date().toISOString();
      await persistConversations();
    }
  } catch (error) {
    console.error('发送消息失败:', error);
    const activeConversation = conversations.value.find((c) => c.id === currentConversationId.value);
    if (activeConversation) {
      const isTimeout = error?.name === 'AbortError';
      activeConversation.messages.push({
        id: Date.now(),
        role: 'assistant',
        content: parseMarkdown(
          isTimeout
            ? '本次请求超时，暂未拿到后端回复。请重试一次，或稍后再试。'
            : '当前网络或服务异常，暂未拿到后端回复。请检查服务状态后重试。'
        )
      });
      activeConversation.lastUpdated = new Date().toISOString();
      await persistConversations();
    }
  } finally {
    if (slowNoticeTimer) clearTimeout(slowNoticeTimer);
    isThinking.value = false;
    setTimeout(scrollToBottom, 80);
  }
};

const updateClock = () => {
  currentTimeText.value = new Date().toLocaleTimeString('zh-CN', {
    hour: '2-digit',
    minute: '2-digit'
  });
};

onMounted(async () => {
  updateClock();
  clockTimer = setInterval(updateClock, 1000 * 30);

  try {
    userProfile.value = await api.getUserProfile();

    const settings = await api.getSettings();
    if (settings?.training_settings) {
      trainingSettings.value = {
        ...trainingSettings.value,
        ...settings.training_settings
      };
      const targetItem = menuItems.find((item) => item.key === 'trainingSettings');
      if (targetItem) targetItem.info = `${trainingSettings.value.fps} FPS`;
    }

    if (settings?.notification_settings) {
      notificationSettings.value = {
        ...notificationSettings.value,
        ...settings.notification_settings
      };
    }

    const history = await api.getTrainingHistory();
    if (Array.isArray(history) && history.length > 0) {
      mockHistory.value = history.map((item, index) => ({
        ...item,
        recommendation: item.recommendation || '建议继续进行步态对称训练，并遵医嘱逐步增加训练时长。',
        note: item.note || `第 ${index + 1} 次训练记录，建议结合治疗师面评持续跟踪。`
      }));
    }

    const loadedConversations = await api.getChatConversations();
    if (Array.isArray(loadedConversations) && loadedConversations.length > 0) {
      conversations.value = loadedConversations;
      currentConversationId.value = loadedConversations[0].id;
    } else {
      conversations.value = [
        {
          id: Date.now().toString(),
          title: '新对话',
          messages: [{ id: Date.now(), role: 'assistant', content: '您好，我是您的康复助手。有什么可以帮助您？' }],
          lastUpdated: new Date().toISOString()
        }
      ];
      currentConversationId.value = conversations.value[0].id;
      await persistConversations();
    }

  } catch (error) {
    console.error('加载初始化数据失败:', error);
  }
});

onUnmounted(() => {
  clearInterval(clockTimer);
  if (trainingTimer) clearInterval(trainingTimer);
  if (assessmentReturnTimer) clearTimeout(assessmentReturnTimer);
  wsManager.disconnect();
});
</script>

<style scoped>
.app-shell {
  height: 100vh;
  max-width: 430px;
  margin: 0 auto;
  background: linear-gradient(180deg, #f7faff 0%, #f4f7fb 20%, #eef2ff 100%);
  display: flex;
  flex-direction: column;
  position: relative;
  overflow: hidden;
}

.top-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px 10px;
  color: #1f2a44;
}

.top-bar__left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.brand-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: linear-gradient(135deg, #4f7cff, #6de7b6);
  box-shadow: 0 0 0 6px rgba(79, 124, 255, 0.12);
}

.brand-title {
  font-size: 14px;
  font-weight: 700;
}

.brand-subtitle {
  font-size: 11px;
  color: #6b7a96;
}

.top-bar__right {
  font-size: 13px;
  color: #60708f;
  font-weight: 600;
}

.page-content {
  flex: 1;
  overflow: hidden;
  padding-bottom: 70px;
}

.page {
  height: 100%;
  overflow-y: auto;
  padding: 10px 14px 24px;
}

.card {
  background: rgba(255, 255, 255, 0.88);
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 18px;
  backdrop-filter: blur(6px);
  box-shadow: 0 10px 30px rgba(68, 88, 140, 0.08);
  padding: 14px;
  margin-bottom: 14px;
}

.card__head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.card__head h3 {
  font-size: 16px;
  color: #1f2a44;
}

.card__head span {
  font-size: 12px;
  color: #7b88a3;
}

.link-btn {
  border: none;
  background: transparent;
  color: #4f7cff;
  font-size: 12px;
  font-weight: 600;
}

.report-header h3 {
  font-size: 18px;
  color: #1f2a44;
}

.report-header p {
  margin-top: 6px;
  color: #6f7d95;
  font-size: 13px;
}

.back-link {
  border: none;
  background: transparent;
  color: #4f7cff;
  font-size: 13px;
  margin-bottom: 8px;
}

.back-link i {
  margin-right: 6px;
}

.report-detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

.detail-label {
  font-size: 12px;
  color: #6f7d95;
}

.detail-value {
  margin-top: 4px;
  font-size: 20px;
  font-weight: 700;
  color: #1f2a44;
}

.detail-text {
  color: #2a3754;
  line-height: 1.6;
  font-size: 14px;
}

.assessment-card {
  margin-bottom: 10px;
}

.assessment-q {
  font-size: 14px;
  font-weight: 600;
  color: #1f2a44;
  margin-bottom: 10px;
}

.assessment-options {
  display: grid;
  grid-template-columns: 1fr;
  gap: 8px;
}

.assessment-option {
  border: 1px solid #dbe6ff;
  border-radius: 10px;
  padding: 10px 12px;
  background: #f7faff;
  color: #304468;
  text-align: left;
  font-size: 13px;
}

.assessment-option.active {
  background: #eaf1ff;
  border-color: #7fa3ff;
  color: #2a4fba;
  font-weight: 600;
}

.assessment-result {
  border: 1px solid #dce8ff;
}

.assessment-submit {
  width: 100%;
  margin-top: 6px;
}

.hero-card {
  display: flex;
  align-items: flex-end;
  justify-content: space-between;
  gap: 12px;
  border-radius: 20px;
  padding: 16px;
  margin-bottom: 14px;
  color: #fff;
  background: linear-gradient(135deg, #4f7cff 0%, #695bff 50%, #4eb6ff 100%);
  box-shadow: 0 14px 36px rgba(79, 124, 255, 0.35);
}

.hero-greeting {
  font-size: 13px;
  opacity: 0.92;
}

.hero-title {
  font-size: 20px;
  margin: 4px 0;
}

.hero-desc {
  font-size: 12px;
  opacity: 0.85;
}

.hero-checkin {
  font-size: 12px;
  white-space: nowrap;
  color: #ffffff;
  background: rgba(255, 255, 255, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.3);
  padding: 7px 12px;
  border-radius: 999px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.hero-checkin.done {
  background: rgba(255, 255, 255, 0.55);
  color: #24479f;
  border-color: rgba(255, 255, 255, 0.5);
}

.stats-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 14px;
}

.stat-card {
  border-radius: 16px;
  padding: 12px;
  color: #18304b;
}

.stat-card p {
  font-size: 12px;
  color: #4d6b93;
}

.stat-card h3 {
  margin-top: 6px;
  font-size: 28px;
  line-height: 1;
}

.stat-card h3 span {
  font-size: 15px;
  margin-left: 3px;
}

.stat-card--blue {
  background: linear-gradient(135deg, #e9f1ff, #dce9ff);
}

.stat-card--green {
  background: linear-gradient(135deg, #ebfff5, #ddf8f0);
}

.chart-wrap {
  height: 168px;
  border-radius: 14px;
  background: linear-gradient(180deg, #f5f8ff, #edf1f9);
  padding: 10px 12px 8px;
}

.line-chart {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.line-chart__svg {
  width: 100%;
  height: 132px;
}

.line-chart__axis {
  stroke: #d3ddef;
  stroke-width: 1;
}

.line-chart__path {
  fill: none;
  stroke: #4f7cff;
  stroke-width: 2.2;
  stroke-linecap: round;
  stroke-linejoin: round;
}

.line-chart__point-hit {
  fill: transparent;
  cursor: pointer;
}

.line-chart__point {
  fill: #f8fbff;
  stroke: #6f94ff;
  stroke-width: 0.95;
  transition: all 0.18s ease;
}

.line-chart__point.is-active {
  fill: #ffffff;
  stroke: #4f7cff;
  stroke-width: 1.15;
}

.line-chart__tooltip-bg {
  fill: #eff4ff;
  stroke: #d7e3ff;
  stroke-width: 0.5;
}

.line-chart__tooltip-text {
  fill: #3f5c96;
  font-size: 2.6px;
  font-weight: 600;
  dominant-baseline: middle;
}

.line-chart__label {
  fill: #7b88a3;
  font-size: 2.9px;
  font-weight: 500;
  dominant-baseline: middle;
}

.link {
  color: #4f7cff !important;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.history-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #f8faff;
  border: 1px solid #e8eefc;
  border-radius: 12px;
  padding: 12px;
}

.history-item--clickable {
  cursor: pointer;
  transition: transform 0.15s ease, box-shadow 0.15s ease;
}

.history-item--clickable:hover {
  transform: translateY(-1px);
  box-shadow: 0 6px 14px rgba(79, 124, 255, 0.12);
}

.history-time {
  font-size: 14px;
  color: #27334f;
  font-weight: 600;
}

.history-level {
  margin-top: 2px;
  font-size: 12px;
  color: #6f7d95;
}

.history-item strong {
  color: #2d63f5;
}

.floating-btn {
  position: absolute;
  right: 20px;
  bottom: 92px;
  border: none;
  border-radius: 999px;
  background: linear-gradient(135deg, #ff9f43, #ff7a4f);
  color: #fff;
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  box-shadow: 0 12px 24px rgba(255, 122, 79, 0.38);
  z-index: 3;
}

.page--camera {
  padding: 0;
  position: relative;
  background: #0f172a;
}

.camera-sim {
  position: absolute;
  left: 12px;
  right: 12px;
  top: 12px;
  bottom: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #5f6f91;
  border-radius: 18px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: linear-gradient(180deg, rgba(255, 255, 255, 0.03), rgba(255, 255, 255, 0.01));
  box-shadow: inset 0 0 0 1px rgba(255, 255, 255, 0.03);
}

.camera-sim i {
  font-size: 86px;
}

.camera-sim p {
  margin-top: 12px;
  font-size: 13px;
}

.camera-overlay {
  position: relative;
  z-index: 2;
  height: 100%;
  padding: 14px;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}

.stream-status {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: rgba(0, 0, 0, 0.38);
  color: #fff;
  border-radius: 12px;
  padding: 10px 12px;
  font-size: 13px;
}

.stream-status__left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.status-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
}

.status-dot.is-live {
  background: #2dd4bf;
  box-shadow: 0 0 0 8px rgba(45, 212, 191, 0.2);
  animation: pulse 1.4s infinite;
}

.status-dot.is-idle {
  background: #fbbf24;
}

.score-panel {
  margin: auto 0;
  align-self: center;
  width: min(320px, 92%);
  text-align: center;
  color: #fff;
  border-radius: 20px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(15, 23, 42, 0.52);
  backdrop-filter: blur(4px);
  padding: 20px;
}

.assist-title {
  font-size: 14px;
  color: #9ab0d8;
}

.score-panel h2 {
  font-size: 38px;
  line-height: 1;
  margin: 10px 0;
}

.feedback {
  color: #d4e4ff;
  line-height: 1.55;
  font-size: 14px;
}

.assist-tip {
  margin-top: 10px;
  font-size: 13px;
  color: #c6dafd;
}

.camera-actions {
  text-align: center;
  transition: all 0.2s ease;
}

.camera-actions--preview-bottom {
  position: absolute;
  left: 12px;
  right: 12px;
  bottom: 28px;
  z-index: 3;
}

.btn {
  border: none;
  border-radius: 999px;
  font-weight: 700;
  padding: 12px 20px;
  font-size: 15px;
}

.btn i {
  margin-right: 8px;
}

.btn-primary {
  color: #fff;
  background: linear-gradient(135deg, #4f7cff, #3b82f6);
}

.btn-danger {
  color: #fff;
  background: linear-gradient(135deg, #ff6b6b, #ef4444);
}

.page--chat {
  padding: 8px 10px 12px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.chat-head {
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 14px;
  padding: 10px 12px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.chat-head button {
  border: none;
  background: transparent;
  color: #51607d;
  font-size: 18px;
}

.chat-head__left {
  display: flex;
  align-items: center;
  gap: 10px;
}

.chat-head h3 {
  font-size: 15px;
  color: #1f2a44;
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
  background: rgba(255, 255, 255, 0.75);
  border: 1px solid rgba(255, 255, 255, 0.9);
  border-radius: 14px;
  padding: 10px;
}

.new-conversation {
  width: 100%;
  padding: 10px;
  border: 1px dashed #b7c4dc;
  color: #5d6a88;
  border-radius: 10px;
  background: #f8fbff;
}

.conversation-item {
  margin-top: 8px;
  border-radius: 10px;
  padding: 10px;
  background: #fff;
  border: 1px solid #edf1fa;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}

.conversation-item__main {
  min-width: 0;
  flex: 1;
}

.conversation-item h4 {
  font-size: 14px;
  color: #1e2a46;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.conversation-item p {
  margin-top: 3px;
  font-size: 12px;
  color: #75819a;
}

.conversation-delete {
  border: none;
  background: #fff1f1;
  color: #d34b4b;
  width: 30px;
  height: 30px;
  border-radius: 8px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.chat-stream {
  flex: 1;
  overflow-y: auto;
  padding: 2px 2px 6px;
}

.bubble-row {
  display: flex;
  align-items: flex-end;
  margin-bottom: 10px;
}

.bubble-row.is-user {
  justify-content: flex-end;
}

.avatar {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  background: #dfeaff;
  color: #3b6df6;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 6px;
}

.bubble {
  max-width: 76%;
  padding: 10px 12px;
  border-radius: 14px;
  font-size: 14px;
  line-height: 1.45;
}

.bubble .markdown-content {
  padding: 0;
  margin: 0;
}

.bubble .markdown-content :deep(*) {
  margin-left: 0;
  padding-left: 0;
}

.bubble .markdown-content :deep(h1),
.bubble .markdown-content :deep(h2),
.bubble .markdown-content :deep(h3),
.bubble .markdown-content :deep(h4),
.bubble .markdown-content :deep(h5),
.bubble .markdown-content :deep(h6),
.bubble .markdown-content :deep(p) {
  margin: 0 0 6px 0;
}

/* 标题分级：让 ### 与 #### 有明显区分 */
.bubble .markdown-content :deep(h2) {
  font-size: 17px;
  font-weight: 750;
  color: #182847;
  line-height: 1.45;
}

.bubble .markdown-content :deep(h3) {
  font-size: 16px;
  font-weight: 700;
  color: #1f2a44;
  line-height: 1.45;
}

.bubble .markdown-content :deep(h4) {
  font-size: 14px;
  font-weight: 650;
  color: #31456b;
  line-height: 1.45;
}

.bubble .markdown-content :deep(p) {
  font-size: 14px;
  color: #21304e;
  line-height: 1.6;
}

.bubble .markdown-content :deep(strong) {
  color: #182847;
  font-weight: 700;
}

.bubble .markdown-content :deep(.md-empty) {
  margin: 0;
  min-height: 4px;
}

.bubble .markdown-content :deep(h1:last-child),
.bubble .markdown-content :deep(h2:last-child),
.bubble .markdown-content :deep(h3:last-child),
.bubble .markdown-content :deep(h4:last-child),
.bubble .markdown-content :deep(h5:last-child),
.bubble .markdown-content :deep(h6:last-child),
.bubble .markdown-content :deep(p:last-child) {
  margin-bottom: 0;
}

.bubble--assistant {
  background: rgba(255, 255, 255, 0.9);
  border: 1px solid #edf1fa;
  color: #21304e;
  border-bottom-left-radius: 4px;
}

.bubble--user {
  background: linear-gradient(135deg, #4f7cff, #4172ff);
  color: #fff;
  border-bottom-right-radius: 4px;
}

.bubble--thinking {
  display: flex;
  gap: 5px;
  align-items: center;
}

.bubble--thinking span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #96a3be;
  animation: thinking 1s infinite;
}

.bubble--thinking span:nth-child(2) {
  animation-delay: 0.15s;
}

.bubble--thinking span:nth-child(3) {
  animation-delay: 0.3s;
}

.chat-input {
  display: grid;
  grid-template-columns: 42px 1fr 42px;
  gap: 8px;
  align-items: center;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 14px;
  padding: 8px;
}

.chat-input input {
  border: 1px solid #d9e3f6;
  border-radius: 999px;
  padding: 10px 14px;
  outline: none;
  background: #fff;
}

.chat-input button {
  width: 42px;
  height: 42px;
  border: none;
  border-radius: 50%;
}

.mic-btn {
  color: #60708f;
  background: #eef3ff;
}

.send-btn {
  color: #fff;
  background: linear-gradient(135deg, #4f7cff, #3b82f6);
}

.profile-card {
  background: linear-gradient(135deg, #ffffff 0%, #f6f9ff 100%);
  border: 1px solid #e8eefc;
  border-radius: 18px;
  padding: 14px;
  margin-bottom: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
}

.profile-avatar {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  background: #e8f0ff;
  color: #4f7cff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 22px;
}

.profile-card h3 {
  color: #1f2a44;
}

.profile-card p {
  margin-top: 3px;
  font-size: 12px;
  color: #6e7c96;
}

.menu-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 4px;
  border-bottom: 1px solid #edf1fa;
}

.menu-row--clickable {
  cursor: pointer;
  transition: background 0.15s ease;
}

.menu-row--clickable:hover {
  background: #f7faff;
}

.menu-row:last-child {
  border-bottom: none;
}

.menu-row > div:first-child {
  display: flex;
  align-items: center;
  gap: 10px;
  color: #2a3754;
}

.form-card {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.subpage-header {
  background: linear-gradient(135deg, #ffffff 0%, #f5f9ff 100%);
}

.enhanced-form-card {
  border-radius: 16px;
  box-shadow: 0 8px 24px rgba(61, 92, 176, 0.08);
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-label {
  font-size: 12px;
  color: #6981aa;
  font-weight: 600;
  letter-spacing: 0.1px;
}

.form-input {
  border: 1px solid #d5e2fb;
  border-radius: 12px;
  padding: 11px 12px;
  background: #f9fbff;
  color: #2b3d61;
  transition: all 0.2s ease;
}

.form-input:focus {
  outline: none;
  border-color: #8aacff;
  box-shadow: 0 0 0 3px rgba(79, 124, 255, 0.14);
  background: #ffffff;
}

.form-slider {
  width: 100%;
  accent-color: #4f7cff;
  margin-top: 4px;
}

.slider-group {
  background: #f7faff;
  border: 1px solid #e6edff;
  border-radius: 12px;
  padding: 10px 12px;
}

.form-submit {
  margin-top: 8px;
}

.switch-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 0;
  border-bottom: 1px solid #eef2f9;
  color: #2b3d61;
  font-size: 14px;
}

.switch-row:last-child {
  border-bottom: none;
}

.ios-switch {
  position: relative;
  display: inline-block;
  width: 42px;
  height: 24px;
}

.ios-switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.ios-slider {
  position: absolute;
  inset: 0;
  background: #d8e1f3;
  border-radius: 999px;
  transition: 0.2s ease;
}

.ios-slider::before {
  content: '';
  position: absolute;
  width: 18px;
  height: 18px;
  left: 3px;
  top: 3px;
  border-radius: 50%;
  background: #ffffff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.15);
  transition: 0.2s ease;
}

.ios-switch input:checked + .ios-slider {
  background: #7ea3ff;
}

.ios-switch input:checked + .ios-slider::before {
  transform: translateX(18px);
}

.setting-value {
  font-size: 12px;
  color: #6a7a97;
  margin-top: 2px;
}

.about-card {
  text-align: center;
}

.about-logo {
  width: 52px;
  height: 52px;
  border-radius: 50%;
  margin: 0 auto 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #4f7cff;
  background: #eaf1ff;
  font-size: 24px;
}

.about-title {
  font-size: 15px;
  font-weight: 700;
  color: #2a3c61;
}

.menu-row i.fa-chevron-right {
  color: #96a3be;
  margin-left: 8px;
  font-size: 12px;
}

.menu-row small {
  color: #8491ab;
}

.btn-logout {
  width: 100%;
  margin-top: 8px;
  background: #fff;
  color: #e34b4b;
  border: 1px solid #f3d3d3;
}

.bottom-nav {
  position: absolute;
  left: 10px;
  right: 10px;
  bottom: 8px;
  height: 60px;
  border-radius: 16px;
  background: rgba(255, 255, 255, 0.92);
  border: 1px solid rgba(255, 255, 255, 0.96);
  box-shadow: 0 10px 30px rgba(56, 73, 124, 0.12);
  display: flex;
}

.nav-item {
  flex: 1;
  border: none;
  background: transparent;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #97a5bf;
  font-size: 12px;
}

.nav-item i {
  font-size: 18px;
  margin-bottom: 4px;
}

.nav-item.active {
  color: #3f73ff;
  font-weight: 700;
}

.safe-area-bottom {
  padding-bottom: env(safe-area-inset-bottom);
}

.markdown-content :deep(strong) {
  font-weight: 700;
}

.markdown-content :deep(code) {
  font-family: Consolas, monospace;
  background: #eef2fa;
  border-radius: 4px;
  padding: 2px 4px;
}

.markdown-content :deep(pre) {
  background: #eef2fa;
  border-radius: 8px;
  padding: 10px;
  overflow-x: auto;
}

/* 列表：紧凑样式；无序与“1.”样式都用圆点展示 */
.bubble .markdown-content :deep(ul),
.bubble .markdown-content :deep(ol) {
  margin: 6px 0;
  padding-left: 12px;
  list-style: none;
}

.bubble .markdown-content :deep(ul > li),
.bubble .markdown-content :deep(ol > li) {
  position: relative;
  margin: 3px 0;
  padding-left: 10px;
  line-height: 1.45;
}

.bubble .markdown-content :deep(ul > li)::before,
.bubble .markdown-content :deep(ol > li)::before {
  content: '•';
  position: absolute;
  left: 0;
  top: 0;
  color: #5d6a88;
  font-weight: 700;
}

@keyframes pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(0.94); opacity: 0.7; }
}

@keyframes thinking {
  0%, 80%, 100% { transform: scale(0.9); opacity: 0.4; }
  40% { transform: scale(1); opacity: 1; }
}
</style>
