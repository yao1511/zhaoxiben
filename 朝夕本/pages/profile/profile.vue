<template>
	<view class="page-container">
		<!-- Status Bar Placeholder -->
		<view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
		<!-- Top Bar -->
		<view class="top-bar">
			<text class="app-title">个人中心</text>
		</view>

		<scroll-view class="main-content" scroll-y>
			<!-- User Profile Section -->
			<view class="user-profile-section">
				<view class="user-profile-card" @click="goToEditProfile">
					<image
						class="user-avatar"
						:src="userInfo.avatar || 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=100&h=100&fit=crop&crop=face'"
						mode="aspectFill"
					></image>
					<view class="user-info">
						<text class="user-nickname">{{ userInfo.nickname || '未设置昵称' }}</text>
						<text class="user-action">编辑个人资料 ›</text>
					</view>
				</view>
			</view>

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
import { BASE_URL } from '@/utils/config.js'

export default {
	components: {
		TabBar
	},
	data() {
		return {
			stats: {
				totalDiaries: 0,
				totalWords: 0
			},
			userInfo: {
				nickname: '',
				avatar: ''
			},
			statusBarHeight: 0
		}
	},
	onLoad() {
		// 获取状态栏高度
		const systemInfo = uni.getSystemInfoSync()
		this.statusBarHeight = systemInfo.statusBarHeight || 0

		this.loadUserInfo()
		this.loadUserStats()
	},
	onShow() {
		this.loadUserInfo()
		this.loadUserStats()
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
					let avatar = res.data.avatar
					if (avatar && !avatar.startsWith('http')) {
						avatar = BASE_URL + avatar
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
		formatWordCount(count) {
			if (!count) return '0'
			if (count >= 10000) {
				return (count / 10000).toFixed(1) + 'w'
			} else if (count >= 1000) {
				return (count / 1000).toFixed(1) + 'k'
			}
			return count.toString()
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

/* Main Content */
.main-content {
	padding-top: 20rpx;
	padding-left: 30rpx;
	padding-right: 30rpx;
	height: calc(100vh - 88rpx - var(--status-bar-height, 0px));
	box-sizing: border-box;
}

/* User Profile Section */
.user-profile-section {
	margin-bottom: 30rpx;
}

.user-profile-card {
	background: #ffffff;
	border-radius: 20rpx;
	padding: 30rpx;
	display: flex;
	align-items: center;
	gap: 24rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	border: 2rpx solid rgba(255,255,255,0.2);
	transition: all 0.3s ease;
}

.user-profile-card:active {
	transform: scale(0.98);
	opacity: 0.9;
}

.user-avatar {
	width: 100rpx;
	height: 100rpx;
	border-radius: 50%;
	border: 4rpx solid rgba(149, 73, 49, 0.1);
	box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.08);
}

.user-info {
	flex: 1;
	display: flex;
	flex-direction: column;
	gap: 8rpx;
}

.user-nickname {
	font-family: 'Manrope', sans-serif;
	font-size: 32rpx;
	font-weight: 600;
	color: #2f3336;
}

.user-action {
	font-size: 26rpx;
	color: #954931;
	font-weight: 500;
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
