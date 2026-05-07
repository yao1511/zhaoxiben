<template>
	<view class="page-container">
		<!-- Status Bar Placeholder -->
		<view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
		<!-- Top Bar -->
		<view class="top-bar">
			<text class="app-title">个人中心</text>
			<view class="top-bar-right">
				<image
					class="avatar"
					:src="userInfo.avatar || 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face'"
					mode="aspectFill"
					@click="goToEditProfile"
				></image>
			</view>
		</view>

		<scroll-view class="main-content" scroll-y>
			<!-- Stats Section -->
			<view class="stats-section">
				<!-- 情绪周报入口 -->
				<view class="mood-weekly-card" @click="goToMoodWeekly">
					<view class="mood-weekly-header">
						<text class="mood-weekly-title">📊 情绪周报</text>
						<text class="mood-weekly-arrow">›</text>
					</view>
					<text class="mood-weekly-desc">查看本周情绪分析</text>
				</view>

				<view class="stats-row">
					<view class="stat-card" @click="goToDiaryHistory">
						<text class="stat-icon">✨</text>
						<text class="stat-label-small">记录总数</text>
						<text class="stat-number-small">{{ stats.totalDiaries || 0 }}</text>
					</view>
					<view class="stat-card" @click="goToDiaryHistory">
						<text class="stat-icon">📝</text>
						<text class="stat-label-small">总字数</text>
						<text class="stat-number-small">{{ formatWordCount(stats.totalWords) }}</text>
					</view>
				</view>
			</view>

			<!-- Storage Section -->
			<view class="storage-section">
				<view class="storage-card">
					<view class="storage-header">
						<view>
							<text class="storage-label">当前使用</text>
							<view class="storage-value-row">
								<text class="storage-number">12.5</text>
								<text class="storage-unit">GB</text>
							</view>
						</view>
						<view class="storage-total">
							<text class="storage-label">总计空间</text>
							<text class="storage-total-value">50 GB</text>
						</view>
					</view>
					<view class="storage-progress">
						<view class="storage-progress-fill" style="width: 25%;"></view>
					</view>
					<view class="storage-legend">
						<view class="legend-item">
							<view class="legend-dot text-diary"></view>
							<text class="legend-text">文本日记 (2.1GB)</text>
						</view>
						<view class="legend-item">
							<view class="legend-dot media-diary"></view>
							<text class="legend-text">媒体文件 (10.4GB)</text>
						</view>
					</view>
				</view>
			</view>

			<!-- Sync Section -->
			<view class="sync-section">
				<view class="sync-card" @click="syncNow">
					<view class="sync-icon-container">
						<text class="sync-icon" :class="{ 'syncing': isSyncing }">🔄</text>
					</view>
					<view class="sync-info">
						<text class="sync-title">云端同步</text>
						<text class="sync-status">{{ syncStatusText }}</text>
					</view>
					<text class="sync-arrow">›</text>
				</view>
			</view>

			<!-- Settings Section -->
			<view class="settings-section">
				<view class="settings-card">
					<view class="setting-item">
						<view class="setting-left">
							<text class="setting-icon">🔔</text>
							<text class="setting-title">每日提醒</text>
						</view>
						<switch 
							class="setting-switch" 
							:checked="dailyReminder"
							@change="toggleDailyReminder"
							color="#954931"
						/>
					</view>
					<view class="setting-divider"></view>
					<view class="setting-item">
						<view class="setting-left">
							<text class="setting-icon">🔒</text>
							<text class="setting-title">隐私模式</text>
						</view>
						<switch 
							class="setting-switch" 
							:checked="privacyMode"
							@change="togglePrivacyMode"
							color="#954931"
						/>
					</view>
					<view class="setting-divider"></view>
					<view class="setting-item">
						<view class="setting-left">
							<text class="setting-icon">☁️</text>
							<text class="setting-title">自动同步照片</text>
						</view>
						<switch 
							class="setting-switch" 
							:checked="autoSyncPhoto"
							@change="toggleAutoSyncPhoto"
							color="#954931"
						/>
					</view>
					<view class="setting-divider"></view>
					<view class="setting-item">
						<view class="setting-left">
							<text class="setting-icon">💾</text>
							<text class="setting-title">自动备份</text>
						</view>
						<switch 
							class="setting-switch" 
							:checked="autoBackup"
							@change="toggleAutoBackup"
							color="#954931"
						/>
					</view>
				</view>
			</view>

			<!-- Logout Section -->
			<view class="logout-section">
				<view class="logout-btn" @click="logout">
					<text class="logout-text">退出登录</text>
				</view>
			</view>

			<!-- Bottom Spacer -->
			<view style="height: 160rpx;" />
		</scroll-view>

		<!-- Tab Bar -->
		<tab-bar current-path="/pages/profile/profile" />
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
			dailyReminder: true,
			privacyMode: false,
			autoSyncPhoto: true,
			autoBackup: false,
			stats: {
				totalDiaries: 0,
				totalWords: 0
			},
			userInfo: {
				nickname: '',
				avatar: ''
			},
			isSyncing: false,
			lastSyncTime: null,
			statusBarHeight: 0
		}
	},
	onLoad() {
		// 获取状态栏高度
		const systemInfo = uni.getSystemInfoSync()
		this.statusBarHeight = systemInfo.statusBarHeight || 0

		this.loadUserInfo()
		this.loadUserStats()
		this.loadSettings()
	},
	onShow() {
		this.loadUserInfo()
		this.loadUserStats()
	},
	computed: {
		syncStatusText() {
			if (this.isSyncing) {
				return '正在同步...'
			}
			if (!this.lastSyncTime) {
				return '从未同步'
			}
			const diff = Date.now() - this.lastSyncTime
			if (diff < 60000) {
				return '刚刚同步'
			} else if (diff < 3600000) {
				return `${Math.floor(diff / 60000)}分钟前同步`
			} else if (diff < 86400000) {
				return `${Math.floor(diff / 3600000)}小时前同步`
			} else {
				return `${Math.floor(diff / 86400000)}天前同步`
			}
		}
	},
	methods: {
		goToDiaryHistory() {
			uni.navigateTo({
				url: '/pages/diary-history/diary-history'
			})
		},
		async loadUserInfo() {
			try {
				const res = await api.getUserInfo()
				if (res.code === 0) {
					// 处理头像URL，确保是完整路径
					const baseUrl = 'http://47.113.230.30:8080'
					let avatar = res.data.avatar
					if (avatar && !avatar.startsWith('http')) {
						avatar = baseUrl + avatar
					}
					
					this.userInfo = {
						nickname: res.data.nickname || '未设置昵称',
						avatar: avatar || 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face'
					}
				}
			} catch (e) {
				console.error('获取用户信息失败:', e)
			}
		},
		async loadUserStats() {
			try {
				const res = await api.getUserStats()
				if (res.code === 0) {
					this.stats = {
						totalDiaries: res.data.totalDiaries || 0,
						totalWords: res.data.totalWords || 0
					}
				}
			} catch (e) {
				console.error('获取统计数据失败:', e)
			}
		},
		goToMoodWeekly() {
			uni.navigateTo({
				url: '/pages/mood-weekly/mood-weekly'
			})
		},
		loadSettings() {
			// 从本地存储加载设置
			this.dailyReminder = uni.getStorageSync('dailyReminder') !== false
			this.privacyMode = uni.getStorageSync('privacyMode') === true
			this.autoSyncPhoto = uni.getStorageSync('autoSyncPhoto') !== false
			this.autoBackup = uni.getStorageSync('autoBackup') === true
		}, 
		formatWordCount(count) {
			if (!count) return '0'
			if (count >= 10000) {
				return (count / 10000).toFixed(1) + 'w'
			} else if (count >= 1000) {
				return (count / 1000).toFixed(1) + 'k'
			}
			return count.toString()
		},
		toggleDailyReminder(e) {
			this.dailyReminder = e.detail.value
			uni.setStorageSync('dailyReminder', this.dailyReminder)
		},
		togglePrivacyMode(e) {
			this.privacyMode = e.detail.value
			uni.setStorageSync('privacyMode', this.privacyMode)
		},
		toggleAutoSyncPhoto(e) {
			this.autoSyncPhoto = e.detail.value
			uni.setStorageSync('autoSyncPhoto', this.autoSyncPhoto)
		},
		toggleAutoBackup(e) {
			this.autoBackup = e.detail.value
			uni.setStorageSync('autoBackup', this.autoBackup)
		},
		async syncNow() {
			if (this.isSyncing) return

			this.isSyncing = true
			uni.showLoading({ title: '正在同步...' })

			try {
				// 模拟同步，实际应该调用同步接口
				await new Promise(resolve => setTimeout(resolve, 1000))
				this.lastSyncTime = Date.now()
				uni.showToast({
					title: '同步成功',
					icon: 'success'
				})
				// 刷新统计数据
				await this.loadUserStats()
			} catch (e) {
				console.error('同步失败:', e)
				uni.showToast({
					title: e.message || '同步失败',
					icon: 'none'
				})
			} finally {
				this.isSyncing = false
				uni.hideLoading()
			}
		},
		goToEditProfile() {
			uni.navigateTo({
				url: '/pages/edit-profile/edit-profile'
			})
		},
		logout() {
			uni.showModal({
				title: '提示',
				content: '确定要退出登录吗？',
				success: (res) => {
					if (res.confirm) {
						// 清除登录信息
						uni.removeStorageSync('token')
						uni.removeStorageSync('userId')
						uni.removeStorageSync('userInfo')

						uni.showToast({
							title: '已退出登录',
							icon: 'success'
						})

						// 跳转到登录页
						setTimeout(() => {
							uni.reLaunch({
								url: '/pages/login/login'
							})
						}, 1500)
					}
				}
			})
		}
	}
}
</script>

<style scoped>
.page-container {
	min-height: 100vh;
	background: #f9f9fb;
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

.app-title {
	font-family: 'Manrope', sans-serif;
	font-size: 34rpx;
	font-weight: 600;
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

/* Main Content */
.main-content {
	padding-top: 20rpx;
	padding-left: 30rpx;
	padding-right: 30rpx;
	height: calc(100vh - 88rpx - var(--status-bar-height, 0px));
	box-sizing: border-box;
}

/* Stats Section */
.stats-section {
	margin-bottom: 40rpx;
}

/* 情绪周报卡片 */
.mood-weekly-card {
	background: linear-gradient(135deg, #FFF5F0 0%, #FFEDE5 100%);
	border-radius: 20rpx;
	padding: 30rpx;
	margin-bottom: 20rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.mood-weekly-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 10rpx;
}

.mood-weekly-title {
	font-family: 'Manrope', sans-serif;
	font-size: 32rpx;
	font-weight: 600;
	color: #954931;
}

.mood-weekly-arrow {
	font-size: 36rpx;
	color: #954931;
}

.mood-weekly-desc {
	font-size: 26rpx;
	color: #8B7355;
}

.streak-card {
	background: #ffffff;
	border-radius: 20rpx;
	padding: 30rpx;
	margin-bottom: 20rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.stat-label {
	display: block;
	font-size: 22rpx;
	color: #5c5f63;
	text-transform: uppercase;
	letter-spacing: 2rpx;
	margin-bottom: 10rpx;
}

.stat-value-row {
	display: flex;
	align-items: baseline;
	gap: 10rpx;
	margin-bottom: 20rpx;
}

.stat-number {
	font-family: 'Manrope', sans-serif;
	font-size: 72rpx;
	font-weight: 300;
	color: #954931;
}

.stat-unit {
	font-family: 'Manrope', sans-serif;
	font-size: 32rpx;
	color: #5c5f63;
}

.progress-bar {
	height: 8rpx;
	background: #f3f3f6;
	border-radius: 4rpx;
	overflow: hidden;
}

.progress-fill {
	height: 100%;
	background: #954931;
	border-radius: 4rpx;
}

.stats-row {
	display: grid;
	grid-template-columns: repeat(2, 1fr);
	gap: 20rpx;
}

.stat-card {
	background: #ffffff;
	border-radius: 20rpx;
	padding: 30rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.stat-icon {
	font-size: 40rpx;
	display: block;
	margin-bottom: 16rpx;
}

.stat-label-small {
	display: block;
	font-size: 20rpx;
	color: #5c5f63;
	text-transform: uppercase;
	letter-spacing: 2rpx;
	margin-bottom: 8rpx;
}

.stat-number-small {
	font-family: 'Manrope', sans-serif;
	font-size: 48rpx;
	font-weight: 600;
	color: #295fa7;
}

.stat-card:nth-child(2) .stat-number-small {
	color: #645a7a;
}

/* Storage Section */
.storage-section {
	margin-bottom: 40rpx;
}

.storage-card {
	background: #ffffff;
	border-radius: 20rpx;
	padding: 30rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.storage-header {
	display: flex;
	justify-content: space-between;
	align-items: flex-end;
	margin-bottom: 30rpx;
}

.storage-label {
	display: block;
	font-size: 20rpx;
	color: #5c5f63;
	text-transform: uppercase;
	letter-spacing: 2rpx;
	margin-bottom: 8rpx;
}

.storage-value-row {
	display: flex;
	align-items: baseline;
	gap: 10rpx;
}

.storage-number {
	font-family: 'Manrope', sans-serif;
	font-size: 56rpx;
	font-weight: 800;
	color: #954931;
}

.storage-unit {
	font-family: 'Manrope', sans-serif;
	font-size: 24rpx;
	color: #5c5f63;
}

.storage-total {
	text-align: right;
}

.storage-total-value {
	font-family: 'Manrope', sans-serif;
	font-size: 32rpx;
	font-weight: 600;
	color: #2f3336;
}

.storage-progress {
	height: 16rpx;
	background: #f3f3f6;
	border-radius: 8rpx;
	padding: 4rpx;
	box-shadow: inset 2rpx 2rpx 4rpx rgba(0,0,0,0.05), inset -2rpx -2rpx 4rpx rgba(255,255,255,1);
	margin-bottom: 24rpx;
}

.storage-progress-fill {
	height: 100%;
	background: linear-gradient(90deg, #954931, #fb9a7d);
	border-radius: 6rpx;
}

.storage-legend {
	display: flex;
	gap: 30rpx;
}

.legend-item {
	display: flex;
	align-items: center;
	gap: 12rpx;
}

.legend-dot {
	width: 16rpx;
	height: 16rpx;
	border-radius: 50%;
}

.legend-dot.text-diary {
	background: #954931;
}

.legend-dot.media-diary {
	background: #295fa7;
}

.legend-text {
	font-size: 20rpx;
	color: #5c5f63;
	text-transform: uppercase;
	letter-spacing: 1rpx;
}

/* Sync Section */
.sync-section {
	margin-bottom: 40rpx;
}

.sync-card {
	background: #eceef1;
	border-radius: 20rpx;
	padding: 24rpx 30rpx;
	display: flex;
	align-items: center;
	gap: 20rpx;
	transition: all 0.3s ease;
}

.sync-card:active {
	background: #e0e3e7;
}

.sync-icon-container {
	width: 80rpx;
	height: 80rpx;
	background: #d6c9ee;
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
}

.sync-icon {
	font-size: 40rpx;
}

.sync-info {
	flex: 1;
}

.sync-title {
	display: block;
	font-size: 28rpx;
	font-weight: 500;
	color: #2f3336;
	margin-bottom: 4rpx;
}

.sync-status {
	font-size: 22rpx;
	color: #5c5f63;
}

.sync-arrow {
	font-size: 40rpx;
	color: #5c5f63;
}

/* Settings Section */
.settings-section {
	margin-bottom: 40rpx;
}

.settings-card {
	background: #ffffff;
	border-radius: 20rpx;
	padding: 0 30rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.setting-item {
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 30rpx 0;
}

.setting-left {
	display: flex;
	align-items: center;
	gap: 20rpx;
}

.setting-icon {
	font-size: 36rpx;
}

.setting-title {
	font-size: 28rpx;
	color: #2f3336;
}

.setting-divider {
	height: 2rpx;
	background: #f3f3f6;
}

.setting-switch {
	transform: scale(0.8);
}

/* Logout Section */
.logout-section {
	margin-bottom: 40rpx;
}

.logout-btn {
	background: #ffffff;
	border-radius: 20rpx;
	padding: 30rpx;
	display: flex;
	justify-content: center;
	align-items: center;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
}

.logout-btn:active {
	opacity: 0.7;
}

.logout-text {
	font-size: 28rpx;
	color: #dc2626;
	font-weight: 500;
}
</style>
