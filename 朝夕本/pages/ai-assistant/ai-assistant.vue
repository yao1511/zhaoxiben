<template>
	<view class="page-container">
		<!-- Status Bar Placeholder -->
		<view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
		<!-- TopAppBar -->
		<view class="top-bar">
			<view class="top-bar-left">
				<text class="page-title">{{ aiConfig.name }}</text>
			</view>
			<view class="top-bar-right" @click="showAiSettings">
				<text class="settings-icon">⚙️</text>
			</view>
		</view>

		<scroll-view 
			class="chat-content" 
			scroll-y 
			:scroll-into-view="scrollIntoView"
			@scroll="onScroll"
			scroll-with-animation
		>
			<!-- Time Marker -->
			<view class="time-marker">
				<text class="time-marker-text">Today, 10:42 AM</text>
			</view>

			<!-- Chat Messages -->
		<view class="chat-messages">
			<view 
				v-for="(msg, index) in messages" 
				:key="index"
				:id="'msg-' + index"
				:class="['message', msg.type === 'user' ? 'user-message' : 'ai-message']"
			>
				<view 
					class="avatar-container" 
					:class="msg.type === 'user' ? 'user-avatar' : 'ai-avatar'"
					@click="msg.type === 'user' ? goToProfile() : showAiSettings()"
				>
					<image 
						v-if="msg.type === 'user' && userAvatar"
						class="avatar-img" 
						:src="userAvatar" 
						mode="aspectFill"
					></image>
					<text v-else-if="msg.type === 'user'" class="avatar-icon">👤</text>
					<image 
						v-else-if="msg.type === 'ai' && aiConfig.avatar"
						class="avatar-img" 
						:src="aiConfig.avatar" 
						mode="aspectFill"
					></image>
					<text v-else class="avatar-icon">🤖</text>
				</view>
				<view class="message-content" :class="msg.type === 'user' ? 'user-content' : 'ai-content'">
					<text class="message-text" :class="{ 'loading-text': msg.isLoading, 'error-text': msg.isError }">
						{{ msg.content }}
					</text>
				</view>
			</view>
		</view>

			<!-- 底部占位，确保最后一条消息能被滚动到可视区域 -->
			<view id="bottom-anchor" style="height: 100rpx;"></view>
	</scroll-view>

		<!-- Bottom Input Area -->
		<view class="input-area">
			<!-- Input Box -->
			<view class="input-container">
				<input
					class="text-input"
					type="text"
					v-model="inputText"
					placeholder="输入消息..."
					confirm-type="send"
					@confirm="sendMessage"
				/>
				<view class="send-btn" @click="sendMessage">
					<text class="send-icon">➤</text>
				</view>
			</view>

			<!-- Quick Suggestions -->
			<scroll-view class="suggestions-scroll" scroll-x :show-scrollbar="false">
				<view class="suggestions">
					<!-- 快捷功能按钮区域 -->
				</view>
			</scroll-view>
		</view>

		<!-- Tab Bar -->
		<tab-bar current-path="/pages/ai-assistant/ai-assistant"></tab-bar>
	</view>
</template>

<script>
import TabBar from '@/components/tab-bar/tab-bar.vue'
import api from '@/utils/api.js'
import { BASE_URL } from '@/utils/config.js'

export default {
	components: {
		TabBar
	},
	data() {
		return {
			inputText: '',
			statusBarHeight: 0,
			isLoading: false,
			scrollIntoView: '',
			shouldAutoScroll: true,
			userAvatar: '',
			aiConfig: {
				name: '时光伴侣',
				avatar: ''
			},
			showSettingsModal: false,
			messages: [
				{
					type: 'ai',
					content: '你好，我是你的时光伴侣，今天想聊聊什么吗？',
					time: new Date()
				}
			]
		}
	},
	onLoad() {
			// 获取状态栏高度
			const systemInfo = uni.getSystemInfoSync()
			this.statusBarHeight = systemInfo.statusBarHeight || 0

			// 加载聊天历史
			this.loadChatHistory()
			
			// 加载用户信息
			this.loadUserInfo()
			
			// 加载AI配置
			this.loadAiConfig()
		},
	methods: {
		goToProfile() {
			uni.navigateTo({
				url: '/pages/edit-profile/edit-profile'
			})
		},
		
		// 加载用户信息
		async loadUserInfo() {
			try {
				const userInfo = uni.getStorageSync('userInfo')
				if (userInfo && userInfo.avatar) {
					this.userAvatar = userInfo.avatar
				}
				
				const res = await api.getUserInfo()
				if (res.code === 0 && res.data) {
					// 处理头像URL，确保是完整路径
					let avatar = res.data.avatar
					if (avatar && !avatar.startsWith('http')) {
						avatar = BASE_URL + avatar
					}
					this.userAvatar = avatar
					
					// 更新本地存储
					const updatedUserInfo = { ...res.data, avatar }
					uni.setStorageSync('userInfo', updatedUserInfo)
				}
			} catch (e) {
				console.error('加载用户信息失败:', e)
			}
		},
		
		// 加载AI配置
		loadAiConfig() {
			const savedConfig = uni.getStorageSync('aiConfig')
			if (savedConfig) {
				this.aiConfig = { ...this.aiConfig, ...savedConfig }
			}
		},
		
		// 显示AI设置弹窗
		showAiSettings() {
			const items = ['修改AI名称', '修改AI头像']
			uni.showActionSheet({
				itemList: items,
				success: (res) => {
					if (res.tapIndex === 0) {
						// 修改名称
						uni.showModal({
							title: '设置AI名称',
							editable: true,
							placeholderText: '输入AI名称',
							content: this.aiConfig.name,
							success: (modalRes) => {
								if (modalRes.confirm && modalRes.content) {
									this.aiConfig.name = modalRes.content
									this.saveAiConfig()
									uni.showToast({
										title: '名称已保存',
										icon: 'success'
									})
								}
							}
						})
					} else if (res.tapIndex === 1) {
						// 修改头像
						this.chooseAiAvatar()
					}
				}
			})
		},
		
		// 选择AI头像
		chooseAiAvatar() {
			uni.chooseImage({
				count: 1,
				sizeType: ['compressed'],
				sourceType: ['album', 'camera'],
				success: (res) => {
					const tempFilePath = res.tempFilePaths[0]
					this.uploadAiAvatar(tempFilePath)
				}
			})
		},
		
		// 上传AI头像
		async uploadAiAvatar(filePath) {
			try {
				uni.showLoading({ title: '上传中...' })
				const token = uni.getStorageSync('token')
				
				uni.uploadFile({
					url: BASE_URL + '/api/file/upload',
					filePath: filePath,
					name: 'file',
					header: {
						'Authorization': token ? `Bearer ${token}` : ''
					},
					success: (res) => {
						const data = JSON.parse(res.data)
						if (data.code === 0) {
							const url = data.data.url
							this.aiConfig.avatar = url.startsWith('http') ? url : BASE_URL + url
							this.saveAiConfig()
							uni.showToast({
								title: '头像已更新',
								icon: 'success'
							})
						} else {
							uni.showToast({
								title: data.message || '上传失败',
								icon: 'none'
							})
						}
					},
					fail: (err) => {
						console.error('上传失败:', err)
						uni.showToast({
							title: '上传失败',
							icon: 'none'
						})
					},
					complete: () => {
						uni.hideLoading()
					}
				})
			} catch (e) {
				console.error('上传头像失败:', e)
				uni.hideLoading()
			}
		},
		
		// 保存AI配置
		saveAiConfig() {
			uni.setStorageSync('aiConfig', this.aiConfig)
		},

		async loadChatHistory() {
			try {
				const res = await api.getChatHistory()
				if (res.code === 0 && res.data && res.data.messages) {
					// 将后端消息格式转换为前端格式
					this.messages = res.data.messages.map(msg => ({
						type: msg.role === 'user' ? 'user' : 'ai',
						content: msg.content,
						time: new Date(msg.createTime)
					}))
				}
			} catch (e) {
				console.error('加载聊天历史失败:', e)
			}
		},

		scrollToBottom() {
			if (!this.shouldAutoScroll) return
			
			console.log('scrollToBottom called, shouldAutoScroll:', this.shouldAutoScroll)
			
			// 延迟执行，确保 DOM 已更新
			setTimeout(() => {
				const lastIndex = this.messages.length - 1
				if (lastIndex >= 0) {
					const msgId = 'msg-' + lastIndex
					console.log('尝试滚动到:', msgId)
					
					// 方法: 使用 scroll-into-view
					this.scrollIntoView = msgId
				}
			}, 100)
		},

		onScroll(e) {
			// 用户手动滚动时，检测是否滚动到底部
			const { scrollTop, scrollHeight, deltaY } = e.detail
			// 如果用户向上滚动，暂停自动滚动
			if (deltaY < 0) {
				this.shouldAutoScroll = false
			}
			// 如果滚动到底部附近，恢复自动滚动
			if (scrollTop + e.detail.height >= scrollHeight - 50) {
				this.shouldAutoScroll = true
			}
		},

		async sendMessage() {
			if (!this.inputText.trim() || this.isLoading) return

			const userMessage = this.inputText.trim()

			// 添加用户消息
			this.messages.push({
				type: 'user',
				content: userMessage,
				time: new Date()
			})
			
			// 滚动到底部 - 延迟确保DOM更新
			setTimeout(() => {
				this.scrollToBottom()
			}, 100)

			this.inputText = ''
			this.isLoading = true

			// 添加 AI 思考中的消息
			const loadingIndex = this.messages.push({
				type: 'ai',
				content: '正在检索你的日记...',
				isLoading: true,
				time: new Date()
			}) - 1
			
			// 滚动到底部显示加载状态 - 延迟确保DOM更新
			setTimeout(() => {
				this.scrollToBottom()
			}, 150)

			try {
				// 使用 RAG 接口（基于日记的智能对话）
				const res = await api.ragChat(userMessage)

				if (res.code === 0) {
					let replyContent = res.data.reply

					// 如果使用了 RAG，显示引用信息
					if (res.data.used_rag && res.data.sources && res.data.sources.length > 0) {
						console.log('RAG 引用了日记:', res.data.sources)
					}

					// 替换为 AI 回复
					this.messages.splice(loadingIndex, 1, {
						type: 'ai',
						content: replyContent,
						time: new Date(),
						usedRag: res.data.used_rag,
						sources: res.data.sources
					})
					
					// AI 回复后滚动到底部 - 延迟确保DOM更新完成
					setTimeout(() => {
						this.scrollToBottom()
					}, 300)
				} else {
					throw new Error(res.message || '发送失败')
				}
			} catch (e) {
				console.error('发送消息失败:', e)
				// 替换为错误消息
				this.messages.splice(loadingIndex, 1, {
					type: 'ai',
					content: '抱歉，我暂时无法回复，请稍后再试。',
					isError: true,
					time: new Date()
				})
				
				// 错误消息也滚动到底部
				this.scrollToBottom()
				
				uni.showToast({
					title: '发送失败',
					icon: 'none'
				})
			} finally {
				this.isLoading = false
			}
		},



		// 使用 RAG 分析情绪
		async analyzeEmotion() {
			this.isLoading = true
			this.messages.push({
				type: 'user',
				content: '分析我的情绪状态',
				time: new Date()
			})

			const loadingIndex = this.messages.push({
				type: 'ai',
				content: '正在分析你的日记...',
				isLoading: true,
				time: new Date()
			}) - 1

			try {
				const res = await api.analyzeEmotionWithRag()
				if (res.code === 0 && res.data) {
					let content = ''
					if (res.data.has_data) {
						content = res.data.analysis || '基于你的日记分析完成'
					} else {
						content = res.data.message || '你还没有写日记记录，开始记录第一篇日记吧！'
					}

					this.messages.splice(loadingIndex, 1, {
						type: 'ai',
						content: content,
						time: new Date()
					})
				}
			} catch (e) {
				console.error('情绪分析失败:', e)
				this.messages.splice(loadingIndex, 1, {
					type: 'ai',
					content: '分析失败，请稍后再试',
					isError: true,
					time: new Date()
				})
			} finally {
				this.isLoading = false
			}
		}
	}
}
</script>

<style scoped>
.page-container {
	min-height: 100vh;
	background: #f9f9fb;
	background-image: 
		radial-gradient(at 0% 0%, rgba(250, 208, 196, 0.3) 0px, transparent 50%),
		radial-gradient(at 100% 0%, rgba(228, 215, 253, 0.2) 0px, transparent 50%);
	position: relative;
}

/* Top Bar */
.status-bar {
	background: rgba(250, 208, 196, 0.6);
	backdrop-filter: blur(24px);
	-webkit-backdrop-filter: blur(24px);
}

.top-bar {
	height: 88rpx;
	background: rgba(250, 208, 196, 0.6);
	backdrop-filter: blur(24px);
	-webkit-backdrop-filter: blur(24px);
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 0 30rpx;
	z-index: 100;
	box-shadow: 4rpx 4rpx 16rpx rgba(0,0,0,0.04), -4rpx -4rpx 16rpx rgba(255,255,255,1);
}

.page-title {
	font-family: 'Manrope', sans-serif;
	font-size: 34rpx;
	font-weight: 700;
	color: #954931;
}

.top-bar-right {
	display: flex;
	align-items: center;
}

.avatar {
	width: 72rpx;
	height: 72rpx;
	border-radius: 50%;
	border: 4rpx solid rgba(255,255,255,0.4);
	box-shadow: 0 2rpx 8rpx rgba(0,0,0,0.1);
}

/* Chat Content */
.chat-content {
	padding-top: 20rpx;
	padding-bottom: 300rpx;
	height: calc(100vh - 88rpx - var(--status-bar-height, 0px));
	box-sizing: border-box;
}

/* Time Marker */
.time-marker {
	display: flex;
	justify-content: center;
	margin: 30rpx 0;
}

.time-marker-text {
	padding: 12rpx 24rpx;
	border-radius: 30rpx;
	font-size: 22rpx;
	color: #5c5f63;
	background: #eceef1;
	font-family: 'Manrope', sans-serif;
	text-transform: uppercase;
	letter-spacing: 2rpx;
}

/* Chat Messages */
.chat-messages {
	padding: 0 30rpx;
	display: flex;
	flex-direction: column;
	gap: 30rpx;
}

.message {
	display: flex;
	gap: 20rpx;
	max-width: 85%;
}

.ai-message {
	align-self: flex-start;
}

.user-message {
	align-self: flex-end;
	flex-direction: row-reverse;
}

.avatar-container {
	width: 80rpx;
	height: 80rpx;
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
}

.ai-avatar {
	background: #ffad94;
}

.user-avatar {
	background: #d6e3ff;
}

.avatar-icon {
	font-size: 36rpx;
}

.avatar-img {
	width: 100%;
	height: 100%;
	border-radius: 50%;
}

.settings-icon {
	font-size: 40rpx;
	padding: 10rpx;
}

.message-content {
	padding: 30rpx;
	border-radius: 24rpx;
}

.ai-content {
	background: #ffffff;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.user-content {
	background: #ffffff;
	box-shadow: 6rpx 6rpx 12rpx rgba(0,0,0,0.03), -6rpx -6rpx 12rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.4);
}

.message-text {
	font-size: 30rpx;
	line-height: 1.6;
	color: #2f3336;
}

/* Analysis Content */
.analysis-content {
	max-width: 90%;
}

.analysis-intro {
	display: block;
	margin-bottom: 20rpx;
	color: #954931;
	font-weight: 500;
}

.analysis-grid {
	display: grid;
	grid-template-columns: repeat(2, 1fr);
	gap: 16rpx;
	margin-bottom: 20rpx;
}

.analysis-item {
	padding: 20rpx;
	background: #f3f3f6;
	border-radius: 16rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	text-align: center;
}

.analysis-icon {
	font-size: 36rpx;
	margin-bottom: 8rpx;
}

.analysis-label {
	font-size: 18rpx;
	color: #5c5f63;
	text-transform: uppercase;
	letter-spacing: 1rpx;
	margin-bottom: 8rpx;
}

.analysis-value {
	font-size: 28rpx;
	font-weight: 700;
	color: #2f3336;
}

.quote-text {
	font-size: 24rpx;
	color: #5c5f63;
	font-style: italic;
}

/* Loading & Error States */
.loading-text {
	color: #999;
	font-style: italic;
}

.error-text {
	color: #e74c3c;
}

/* Suggestions */
.suggestions-scroll {
	padding: 16rpx 30rpx 10rpx;
	overflow-x: auto;
	white-space: nowrap;
}

.suggestions-scroll::-webkit-scrollbar {
	display: none;
}

.suggestions {
	display: inline-flex;
	gap: 16rpx;
	padding-right: 30rpx;
}

.suggestion-btn {
	display: flex;
	align-items: center;
	gap: 8rpx;
	padding: 16rpx 24rpx;
	border-radius: 32rpx;
	background: #ffffff;
	border: 2rpx solid rgba(175, 178, 182, 0.2);
	white-space: nowrap;
	box-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.04);
	box-shadow: 0 4rpx 12rpx rgba(0, 0, 0, 0.05);
	transition: all 0.3s ease;
}

.suggestion-btn:active {
	background: #ffad94;
	border-color: #ffad94;
	transform: scale(0.98);
}

.suggestion-icon {
	font-size: 28rpx;
}

.suggestion-text {
	font-size: 24rpx;
	color: #5c5f63;
	font-family: 'Manrope', sans-serif;
}

.suggestion-btn:active .suggestion-text {
	color: #692812;
}

/* Input Area */
.input-area {
	position: fixed;
	bottom: 98rpx;
	left: 0;
	right: 0;
	padding: 0 30rpx 2rpx;
	padding-bottom: calc(env(safe-area-inset-bottom, 2rpx) + 2rpx);
	z-index: 100;
	background: linear-gradient(to top, rgba(249, 249, 251, 1) 0%, rgba(249, 249, 251, 0.95) 70%, rgba(249, 249, 251, 0) 100%);
}

.input-container {
	display: flex;
	align-items: center;
	gap: 16rpx;
	background: #ffffff;
	border-radius: 50rpx;
	padding: 16rpx 16rpx 16rpx 30rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	min-height: 100rpx;
}

.text-input {
	flex: 1;
	font-size: 30rpx;
	color: #2f3336;
	min-height: 60rpx;
	line-height: 1.5;
}

.send-btn {
	width: 88rpx;
	height: 88rpx;
	background: #954931;
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
}

.send-icon {
	font-size: 32rpx;
	color: #ffffff;
}
</style>
