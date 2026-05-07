<template>
	<view class="page-container time-gradient-bg">
		<!-- Status Bar Placeholder -->
		<view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
		<!-- TopAppBar -->
		<view class="top-bar">
			<view class="top-bar-left">
				<view class="time-info">
					<text class="time-text">{{ currentTime }}</text>
					<view class="weather-info">
						<text class="weather-icon">{{ weatherIcon }}</text>
						<text class="weather-text">{{ weatherText }}</text>
					</view>
				</view>
			</view>
			<text class="app-title">朝夕本</text>
			<view class="top-bar-right">
				<image 
					class="avatar" 
					:src="userAvatar || 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face'"
					mode="aspectFill"
					@click="goToProfile"
				></image>
			</view>
		</view>

		<scroll-view class="main-content" scroll-y>
			<!-- Welcome Section -->
			<view class="welcome-section">
				<text class="welcome-title">{{ greeting }}，此刻</text>
				<text class="welcome-subtitle">{{ subtitle }}</text>
			</view>

			<!-- Core Editing Area -->
			<view class="editor-container">
				<view class="editor-card">
					<textarea 
						class="editor-textarea"
						:placeholder="placeholder"
						v-model="diaryContent"
						maxlength="2000"
					></textarea>
					<view class="editor-footer">
						<text class="date-text">{{ currentDate }}</text>
						<text class="word-count">{{ wordCount }}/2000</text>
					</view>
				</view>
			</view>
			
			<!-- 图片预览区域 -->
			<view v-if="diaryImages.length > 0" class="image-preview-section">
				<view class="image-list">
					<view 
						v-for="(img, index) in diaryImages" 
						:key="index"
						class="image-item"
					>
						<image :src="img" mode="aspectFill" class="preview-img" />
						<view class="remove-btn" @click="removeImage(index)">
							<text class="remove-icon">×</text>
						</view>
					</view>
				</view>
			</view>
			
			<!-- 录音状态提示 -->
			<view v-if="isRecording" class="recording-indicator">
				<view class="recording-wave">
					<view class="wave-bar"></view>
					<view class="wave-bar"></view>
					<view class="wave-bar"></view>
					<view class="wave-bar"></view>
					<view class="wave-bar"></view>
				</view>
				<text class="recording-text">正在录音，点击语音按钮停止</text>
			</view>

			<!-- Weather Selector -->
			<view class="selector-section">
				<view class="selector-row">
					<text class="selector-label">天气</text>
					<view class="selector-options">
						<view 
							class="option-btn" 
							:class="{ active: weather === 'sunny' }"
							@click="selectWeather('sunny')"
						>
							<text class="option-icon">☀️</text>
							<text class="option-text">晴</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: weather === 'cloudy' }"
							@click="selectWeather('cloudy')"
						>
							<text class="option-icon">☁️</text>
							<text class="option-text">多云</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: weather === 'rainy' }"
							@click="selectWeather('rainy')"
						>
							<text class="option-icon">🌧️</text>
							<text class="option-text">雨</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: weather === 'snowy' }"
							@click="selectWeather('snowy')"
						>
							<text class="option-icon">❄️</text>
							<text class="option-text">雪</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: weather === 'windy' }"
							@click="selectWeather('windy')"
						>
							<text class="option-icon">🌬️</text>
							<text class="option-text">微风</text>
						</view>
					</view>
				</view>

				<!-- Mood Selector -->
				<view class="selector-row">
					<text class="selector-label">心情</text>
					<view class="selector-options">
						<view 
							class="option-btn" 
							:class="{ active: mood === 'happy' }"
							@click="selectMood('happy')"
						>
							<text class="option-icon">😊</text>
							<text class="option-text">愉悦</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: mood === 'calm' }"
							@click="selectMood('calm')"
						>
							<text class="option-icon">😌</text>
							<text class="option-text">平静</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: mood === 'sad' }"
							@click="selectMood('sad')"
						>
							<text class="option-icon">😔</text>
							<text class="option-text">忧郁</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: mood === 'energetic' }"
							@click="selectMood('energetic')"
						>
							<text class="option-icon">⚡</text>
							<text class="option-text">活力</text>
						</view>
						<view 
							class="option-btn" 
							:class="{ active: mood === 'thoughtful' }"
							@click="selectMood('thoughtful')"
						>
							<text class="option-icon">🤔</text>
							<text class="option-text">思索</text>
						</view>
					</view>
				</view>
			</view>

			<!-- AI Suggestion -->
			<view class="ai-suggestion" @click="goToAI">
				<text class="ai-icon">✨</text>
				<text class="ai-text">{{ aiSuggestion }}</text>
			</view>

			<!-- Multimedia Entrance -->
			<view class="multimedia-section">
				<view class="media-btn" @click="recordVoice">
					<view class="media-icon voice-icon">🎤</view>
					<text class="media-text">语音录入</text>
				</view>
				<view class="media-btn" @click="takePhoto">
					<view class="media-icon photo-icon">📷</view>
					<text class="media-text">即时拍照</text>
				</view>
				<view class="media-btn" @click="goToHistory">
					<view class="media-icon card-icon">📚</view>
					<text class="media-text">历史日记</text>
				</view>
			</view>

			<!-- Bottom Spacer -->
			<view style="height: 160rpx;" />
		</scroll-view>

		<!-- Floating Save Button -->
		<view class="floating-save-btn" @click="saveDiary">
			<view class="save-icon-container">
				<text class="save-icon">✓</text>
			</view>
		</view>

		<!-- Tab Bar -->
		<tab-bar current-path="/pages/write-diary/write-diary" />
	</view>
</template>

<script>
import TabBar from '@/components/tab-bar/tab-bar.vue'
import api from '@/utils/api.js'

export default {
	components: {
		TabBar
	},
	data() {
		return {
			diaryContent: '',
			weather: 'sunny',
			mood: 'calm',
			statusBarHeight: 0,
			currentTime: '',
			currentDate: '',
			userAvatar: '',
			aiSuggestion: '今天早上的第一缕阳光让你想到了什么？',
			isSubmitting: false,
			isRecording: false,
			diaryImages: []
		}
	},
	computed: {
		wordCount() {
			return this.diaryContent.length
		},
		greeting() {
			const hour = new Date().getHours()
			if (hour < 6) return '夜深了'
			if (hour < 9) return '早安'
			if (hour < 12) return '上午好'
			if (hour < 14) return '中午好'
			if (hour < 18) return '下午好'
			return '晚上好'
		},
		subtitle() {
			const hour = new Date().getHours()
			if (hour < 6) return '夜深人静，适合沉淀心情'
			if (hour < 9) return '清晨的光影，值得被温柔记录'
			if (hour < 12) return '新的一天，充满期待'
			if (hour < 14) return '午后的时光，悠闲自在'
			if (hour < 18) return '夕阳西下，思绪万千'
			return '星光点点，记录今天的故事'
		},
		placeholder() {
			const placeholders = [
				'此刻想留下什么...',
				'记录下这一刻的想法...',
				'今天发生了什么有趣的事？',
				'写下你的心情...',
				'把美好的瞬间记录下来...'
			]
			return placeholders[Math.floor(Math.random() * placeholders.length)]
		},
		weatherIcon() {
			const icons = {
				'sunny': '☀️',
				'cloudy': '☁️',
				'rainy': '🌧️',
				'snowy': '❄️',
				'windy': '🌬️'
			}
			return icons[this.weather] || '🌬️'
		},
		weatherText() {
			const texts = {
				'sunny': '晴朗',
				'cloudy': '多云',
				'rainy': '下雨',
				'snowy': '下雪',
				'windy': '微风'
			}
			return texts[this.weather] || '微风'
		}
	},
	onLoad() {
		// 获取状态栏高度
		const systemInfo = uni.getSystemInfoSync()
		this.statusBarHeight = systemInfo.statusBarHeight || 0
		
		// 更新时间
		this.updateTime()
		setInterval(() => this.updateTime(), 60000)
		
		// 加载用户信息
		this.loadUserInfo()
	},
	methods: {
		// 更新时间
		updateTime() {
			const now = new Date()
			const hours = now.getHours().toString().padStart(2, '0')
			const minutes = now.getMinutes().toString().padStart(2, '0')
			this.currentTime = `${hours}:${minutes}`
			
			const month = now.getMonth() + 1
			const day = now.getDate()
			const weekDays = ['日', '一', '二', '三', '四', '五', '六']
			const weekDay = weekDays[now.getDay()]
			this.currentDate = `${month}月${day}日 周${weekDay}`
		},
		
		// 加载用户信息
		async loadUserInfo() {
			try {
				const userInfo = uni.getStorageSync('userInfo')
				if (userInfo && userInfo.avatar) {
					this.userAvatar = userInfo.avatar
				}
				
				// 从后端获取最新用户信息
				const res = await api.getUserInfo()
				if (res.code === 0 && res.data) {
					// 处理头像URL，确保是完整路径
					const baseUrl = 'http://47.113.230.30:8080'
					let avatar = res.data.avatar
					if (avatar && !avatar.startsWith('http')) {
						avatar = baseUrl + avatar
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
		
		selectWeather(type) {
			this.weather = type
		},
		
		selectMood(type) {
			this.mood = type
		},
		
		goToProfile() {
			uni.navigateTo({
				url: '/pages/edit-profile/edit-profile'
			})
		},
		
		goToAI() {
			uni.switchTab({
				url: '/pages/ai-assistant/ai-assistant'
			})
		},
		
		goToHistory() {
			uni.navigateTo({
				url: '/pages/diary-history/diary-history'
			})
		},
		
		// 语音录入
		recordVoice() {
			const recorderManager = uni.getRecorderManager()
			
			// 检查是否正在录音
			if (this.isRecording) {
				// 停止录音
				recorderManager.stop()
				this.isRecording = false
				uni.hideLoading()
				return
			}
			
			// 开始录音
			this.isRecording = true
			uni.showLoading({
				title: '正在录音...',
				mask: true
			})
			
			recorderManager.onStart(() => {
				console.log('录音开始')
			})
			
			recorderManager.onStop((res) => {
				console.log('录音结束', res)
				this.isRecording = false
				uni.hideLoading()
				
				// 将录音文件转为文字（这里使用模拟数据，实际应该调用语音识别API）
				this.recognizeVoice(res.tempFilePath)
			})
			
			recorderManager.onError((err) => {
				console.error('录音错误', err)
				this.isRecording = false
				uni.hideLoading()
				uni.showToast({
					title: '录音失败',
					icon: 'none'
				})
			})
			
			// 开始录音，最长60秒
			recorderManager.start({
				duration: 60000,
				sampleRate: 16000,
				numberOfChannels: 1,
				encodeBitRate: 96000,
				format: 'mp3'
			})
			
			// 5秒后自动停止（演示用）
			setTimeout(() => {
				if (this.isRecording) {
					recorderManager.stop()
				}
			}, 5000)
		},
		
		// 语音识别（模拟）
		async recognizeVoice(filePath) {
			uni.showLoading({ title: '识别中...' })
			
			// 模拟语音识别结果
			setTimeout(() => {
				uni.hideLoading()
				const mockTexts = [
					'今天天气真好，心情也很愉快。',
					'工作上遇到了一些挑战，但我相信可以解决。',
					'和朋友一起吃饭，聊了很多有趣的话题。',
					'今天学到了很多新知识，感觉很充实。'
				]
				const recognizedText = mockTexts[Math.floor(Math.random() * mockTexts.length)]
				
				// 追加到日记内容
				if (this.diaryContent) {
					this.diaryContent += '\n' + recognizedText
				} else {
					this.diaryContent = recognizedText
				}
				
				uni.showToast({
					title: '语音识别完成',
					icon: 'success'
				})
			}, 1500)
		},
		
		// 即时拍照
		takePhoto() {
			uni.chooseImage({
				count: 1,
				sizeType: ['compressed'],
				sourceType: ['camera', 'album'],
				success: (res) => {
					const tempFilePath = res.tempFilePaths[0]
					this.uploadPhoto(tempFilePath)
				},
				fail: (err) => {
					console.error('选择图片失败', err)
				}
			})
		},
		
		// 上传图片
		async uploadPhoto(filePath) {
			try {
				uni.showLoading({ title: '上传中...' })
				const token = uni.getStorageSync('token')
				
				uni.uploadFile({
					url: 'http://47.113.230.30:8080/api/file/upload',
					filePath: filePath,
					name: 'file',
					header: {
						'Authorization': token ? `Bearer ${token}` : ''
					},
					success: (res) => {
						const data = JSON.parse(res.data)
						if (data.code === 0) {
							// 拼接完整URL
							const baseUrl = 'http://47.113.230.30:8080'
							const url = data.data.url
							const imageUrl = url.startsWith('http') ? url : baseUrl + url
							
							// 添加到图片列表
							this.diaryImages.push(imageUrl)
							
							uni.showToast({
								title: '上传成功',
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
						console.error('上传失败', err)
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
				console.error('上传图片失败', e)
				uni.hideLoading()
			}
		},
		
		// 删除图片
		removeImage(index) {
			this.diaryImages.splice(index, 1)
		},
		
		async saveDiary() {
			if (!this.diaryContent.trim()) {
				uni.showToast({
					title: '请先写点什么吧',
					icon: 'none'
				})
				return
			}
			
			if (this.isSubmitting) {
				return
			}
			
			this.isSubmitting = true
			uni.showLoading({
				title: '保存中...'
			})
			
			try {
				const data = {
					content: this.diaryContent.trim(),
					weather: this.weather,
					mood: this.mood,
					images: this.diaryImages,
					voiceUrl: '',
					tags: [],
					isPublic: false
				}
				
				console.log('保存日记数据:', data)
				console.log('图片列表:', this.diaryImages)
				
				const res = await api.createDiary(data)
				
				if (res.code === 0) {
					uni.showToast({
						title: '日记保存成功',
						icon: 'success'
					})
					
					// 清空内容
					this.diaryContent = ''
					this.weather = 'sunny'
					this.mood = 'calm'
					this.diaryImages = []
					
					// 延迟跳转到历史页面
					setTimeout(() => {
						uni.navigateTo({
							url: '/pages/diary-history/diary-history'
						})
					}, 1500)
				} else {
					throw new Error(res.message || '保存失败')
				}
			} catch (e) {
				console.error('保存日记失败:', e)
				uni.showToast({
					title: e.message || '保存失败，请重试',
					icon: 'none'
				})
			} finally {
				this.isSubmitting = false
				uni.hideLoading()
			}
		}
	}
}
</script>

<style scoped>
.page-container {
	min-height: 100vh;
	position: relative;
}

/* Status Bar Placeholder */
.status-bar {
	background: rgba(250, 250, 251, 0.6);
	backdrop-filter: blur(20px);
	-webkit-backdrop-filter: blur(20px);
}

/* Top Bar */
.top-bar {
	height: 88rpx;
	background: rgba(250, 250, 251, 0.6);
	backdrop-filter: blur(20px);
	-webkit-backdrop-filter: blur(20px);
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 0 30rpx;
	z-index: 100;
	box-shadow: 4rpx 4rpx 16rpx rgba(0,0,0,0.04), -4rpx -4rpx 16rpx rgba(255,255,255,1);
}

.top-bar-left {
	display: flex;
	align-items: center;
}

.time-info {
	display: flex;
	flex-direction: column;
}

.time-text {
	font-family: 'Manrope', sans-serif;
	font-size: 26rpx;
	font-weight: 700;
	color: #7c2d12;
}

.weather-info {
	display: flex;
	align-items: center;
	gap: 6rpx;
}

.weather-icon {
	font-size: 20rpx;
}

.weather-text {
	font-size: 20rpx;
	color: #78716c;
}

.app-title {
	font-family: 'Manrope', sans-serif;
	font-size: 36rpx;
	font-weight: 600;
	color: #7c2d12;
	letter-spacing: -0.5rpx;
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

/* Main Content */
.main-content {
	padding-top: 20rpx;
	height: calc(100vh - 88rpx - var(--status-bar-height, 0px));
	box-sizing: border-box;
}

/* Welcome Section */
.welcome-section {
	padding: 30rpx;
	margin-bottom: 20rpx;
}

.welcome-title {
	font-family: 'Manrope', sans-serif;
	font-size: 48rpx;
	font-weight: 300;
	color: #2f3336;
	display: block;
	margin-bottom: 10rpx;
}

.welcome-subtitle {
	font-size: 28rpx;
	color: #5c5f63;
}

/* Editor */
.editor-container {
	padding: 0 30rpx;
	margin-bottom: 30rpx;
}

.editor-card {
	background: #ffffff;
	border-radius: 24rpx;
	padding: 40rpx;
	min-height: 500rpx;
	box-shadow: 10rpx 10rpx 40rpx rgba(0,0,0,0.03), -10rpx -10rpx 40rpx rgba(255,255,255,1);
	display: flex;
	flex-direction: column;
}

.editor-textarea {
	flex: 1;
	min-height: 400rpx;
	font-size: 32rpx;
	line-height: 1.6;
	color: #2f3336;
	background: transparent;
	border: none;
	resize: none;
}

.editor-footer {
	margin-top: 30rpx;
	display: flex;
	justify-content: space-between;
	align-items: center;
}

.date-text {
	font-size: 24rpx;
	color: #78716c;
}

.word-count {
	font-size: 24rpx;
	color: #a8a29e;
}

/* Selector Section */
.selector-section {
	padding: 0 30rpx;
	margin-bottom: 30rpx;
}

.selector-row {
	display: flex;
	align-items: center;
	margin-bottom: 24rpx;
}

.selector-label {
	font-size: 28rpx;
	font-weight: 600;
	color: #2f3336;
	width: 80rpx;
	margin-right: 20rpx;
}

.selector-options {
	flex: 1;
	display: flex;
	gap: 16rpx;
	overflow-x: auto;
}

.option-btn {
	display: flex;
	align-items: center;
	gap: 8rpx;
	padding: 16rpx 24rpx;
	background: rgba(255,255,255,0.6);
	border-radius: 50rpx;
	border: 2rpx solid transparent;
	transition: all 0.3s ease;
}

.option-btn.active {
	background: rgba(255,255,255,0.9);
	border-color: #4a90e2;
	box-shadow: 0 4rpx 12rpx rgba(74,144,226,0.2);
}

.option-icon {
	font-size: 28rpx;
}

.option-text {
	font-size: 24rpx;
	color: #5c5f63;
	white-space: nowrap;
}

.option-btn.active .option-text {
	color: #4a90e2;
	font-weight: 600;
}

/* AI Suggestion */
.ai-suggestion {
	margin: 0 30rpx 30rpx;
	padding: 30rpx;
	background: linear-gradient(135deg, rgba(124,58,237,0.1) 0%, rgba(236,72,153,0.1) 100%);
	border-radius: 20rpx;
	display: flex;
	align-items: center;
	gap: 16rpx;
}

.ai-icon {
	font-size: 36rpx;
}

.ai-text {
	flex: 1;
	font-size: 28rpx;
	color: #7c3aed;
	font-weight: 500;
}

/* Multimedia Section */
.multimedia-section {
	padding: 0 30rpx;
	display: flex;
	gap: 20rpx;
}

.media-btn {
	flex: 1;
	background: rgba(255,255,255,0.8);
	border-radius: 20rpx;
	padding: 30rpx 20rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 12rpx;
	box-shadow: 4rpx 4rpx 16rpx rgba(0,0,0,0.04), -4rpx -4rpx 16rpx rgba(255,255,255,1);
}

.media-icon {
	width: 80rpx;
	height: 80rpx;
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	font-size: 36rpx;
}

.voice-icon {
	background: linear-gradient(135deg, #fbbf24 0%, #f59e0b 100%);
}

.photo-icon {
	background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
}

.card-icon {
	background: linear-gradient(135deg, #a78bfa 0%, #8b5cf6 100%);
}

.media-text {
	font-size: 24rpx;
	color: #5c5f63;
	font-weight: 500;
}

/* Floating Save Button */
.floating-save-btn {
	position: fixed;
	bottom: 180rpx;
	right: 40rpx;
	z-index: 1000;
}

.save-icon-container {
	width: 100rpx;
	height: 100rpx;
	background: linear-gradient(135deg, #10b981 0%, #059669 100%);
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 8rpx 24rpx rgba(16,185,129,0.4);
}

.save-icon {
	color: #fff;
	font-size: 48rpx;
	font-weight: 700;
}

/* Time Gradient Background */
.time-gradient-bg {
	background: linear-gradient(135deg, #e0e7ff 0%, #d1e0ff 25%, #e8d5ff 50%, #ffd5e5 75%, #ffe8d5 100%);
}

/* 图片预览区域 */
.image-preview-section {
	padding: 0 30rpx;
	margin-bottom: 30rpx;
}

.image-list {
	display: flex;
	flex-wrap: wrap;
	gap: 20rpx;
}

.image-item {
	position: relative;
	width: 200rpx;
	height: 200rpx;
	border-radius: 16rpx;
	overflow: hidden;
}

.preview-img {
	width: 100%;
	height: 100%;
}

.remove-btn {
	position: absolute;
	top: 8rpx;
	right: 8rpx;
	width: 40rpx;
	height: 40rpx;
	background: rgba(0, 0, 0, 0.5);
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
}

.remove-icon {
	color: #fff;
	font-size: 28rpx;
}

/* 录音状态指示器 */
.recording-indicator {
	margin: 0 30rpx 30rpx;
	padding: 30rpx;
	background: rgba(251, 191, 36, 0.1);
	border-radius: 20rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 20rpx;
}

.recording-wave {
	display: flex;
	align-items: center;
	gap: 8rpx;
	height: 40rpx;
}

.wave-bar {
	width: 8rpx;
	background: #f59e0b;
	border-radius: 4rpx;
	animation: wave 1s ease-in-out infinite;
}

.wave-bar:nth-child(1) { height: 20rpx; animation-delay: 0s; }
.wave-bar:nth-child(2) { height: 32rpx; animation-delay: 0.1s; }
.wave-bar:nth-child(3) { height: 40rpx; animation-delay: 0.2s; }
.wave-bar:nth-child(4) { height: 32rpx; animation-delay: 0.3s; }
.wave-bar:nth-child(5) { height: 20rpx; animation-delay: 0.4s; }

@keyframes wave {
	0%, 100% { transform: scaleY(0.5); }
	50% { transform: scaleY(1); }
}

.recording-text {
	font-size: 28rpx;
	color: #f59e0b;
	font-weight: 500;
}
</style>
