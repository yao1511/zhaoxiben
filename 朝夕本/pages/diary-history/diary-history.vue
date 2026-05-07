<template>
	<view class="page-container">
		<!-- Status Bar Placeholder -->
		<view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
		<!-- TopAppBar -->
		<view class="top-bar">
			<view class="back-btn" @click="goBack">
				<text class="back-icon">←</text>
			</view>
			<text class="page-title">时光流影</text>
			<view class="top-actions">
				<view class="action-btn" @click="showSearch">
					<text class="action-icon">🔍</text>
				</view>
				<view class="action-btn" @click="showFilter">
					<text class="action-icon">≡</text>
				</view>
			</view>
		</view>

		<scroll-view class="main-content" scroll-y @scrolltolower="loadMore">
			<!-- Stats Summary -->
			<view class="stats-section" v-if="stats.totalDiaries > 0">
				<view class="stat-item">
					<text class="stat-number">{{ stats.totalDiaries }}</text>
					<text class="stat-label">篇日记</text>
				</view>
				<view class="stat-item">
					<text class="stat-number">{{ stats.totalWords }}</text>
					<text class="stat-label">个字</text>
				</view>
				<view class="stat-item">
					<text class="stat-number">{{ stats.streakDays }}</text>
					<text class="stat-label">天连续</text>
				</view>
			</view>

			<!-- Month Header -->
			<view class="month-header">
				<view>
					<text class="month-title">{{ currentMonth }}</text>
					<text class="month-subtitle">{{ currentYear }} · 共 {{ diaries.length }} 篇</text>
				</view>
			</view>

			<!-- Loading State -->
			<view v-if="loading && page === 1" class="loading-container">
				<text class="loading-text">加载中...</text>
			</view>

			<!-- Empty State -->
			<view v-else-if="diaries.length === 0" class="empty-container">
				<text class="empty-icon">📝</text>
				<text class="empty-title">还没有日记</text>
				<text class="empty-subtitle">开始记录你的第一篇日记吧</text>
				<button class="write-btn" @click="goWrite">去写日记</button>
			</view>

			<!-- Diary Cards Grid -->
			<view v-else class="cards-grid">
				<view 
					v-for="(diary, index) in diaries" 
					:key="diary.id"
					class="diary-card"
					@click="viewDiary(diary)"
				>
					<view class="card-header">
						<view class="card-date">
							<text class="date-number">{{ formatDay(diary.createTime) }}</text>
							<text class="date-week">{{ formatWeekday(diary.createTime) }}</text>
						</view>
						<view class="card-tags">
							<text class="tag-icon">{{ getWeatherIcon(diary.weather) }}</text>
							<text class="tag-icon">{{ getMoodIcon(diary.mood) }}</text>
						</view>
					</view>
					<image
						v-if="diary.images && diary.images.length > 0"
						class="card-image"
						:src="getFullImageUrl(diary.images[0])"
						mode="aspectFill"
					></image>
					<view class="card-content">
						<text class="card-excerpt">{{ getExcerpt(diary.content) }}</text>
					</view>
					<view class="card-footer">
						<text class="tag">{{ diary.wordCount }} 字</text>
						<text class="time">{{ formatTime(diary.createTime) }}</text>
					</view>
				</view>
			</view>

			<!-- Load More -->
			<view v-if="loading && page > 1" class="loading-more">
				<text class="loading-text">加载更多...</text>
			</view>
			<view v-else-if="!hasMore && diaries.length > 0" class="no-more">
				<text class="no-more-text">没有更多了</text>
			</view>

			<!-- Bottom Spacer -->
			<view style="height: 200rpx;"></view>
		</scroll-view>

		<!-- Floating Write Button -->
		<view class="floating-write-btn" @click="goWrite">
			<text class="write-icon">✏️</text>
		</view>
	</view>
</template>

<script>
import api, { getFullImageUrl } from '@/utils/api.js'

export default {
	data() {
		return {
			diaries: [],
			loading: false,
			page: 1,
			pageSize: 20,
			hasMore: true,
			statusBarHeight: 0,
			stats: {
				totalDiaries: 0,
				totalWords: 0,
				streakDays: 0
			}
		}
	},
	computed: {
		currentMonth() {
			const months = ['一月', '二月', '三月', '四月', '五月', '六月', '七月', '八月', '九月', '十月', '十一月', '十二月']
			return months[new Date().getMonth()]
		},
		currentYear() {
			return new Date().getFullYear()
		}
	},
	onLoad() {
		// 获取状态栏高度
		const systemInfo = uni.getSystemInfoSync()
		this.statusBarHeight = systemInfo.statusBarHeight || 0
		
		this.loadDiaries()
		this.loadStats()
	},
	onShow() {
		// 页面显示时刷新数据
		this.refreshData()
	},
	onPullDownRefresh() {
		this.refreshData().then(() => {
			uni.stopPullDownRefresh()
		})
	},
	methods: {
		// 获取完整图片 URL
		getFullImageUrl(url) {
			if (!url) return ''
			if (url.startsWith('http')) return url
			return 'http://47.113.230.30:8080' + url
		},

		// 刷新数据
		async refreshData() {
			this.page = 1
			this.diaries = []
			this.hasMore = true
			await this.loadDiaries()
			await this.loadStats()
		},
		
		// 加载日记列表
		async loadDiaries() {
			if (this.loading || !this.hasMore) return

			this.loading = true
			try {
				const res = await api.getDiaryList(this.page, this.pageSize)

				if (res.code === 0) {
					const list = res.data.list || []
					if (this.page === 1) {
						this.diaries = list
					} else {
						this.diaries = [...this.diaries, ...list]
					}
					this.hasMore = this.diaries.length < res.data.total
					if (this.hasMore) {
						this.page++
					}
				}
			} catch (e) {
				console.error('加载日记失败:', e)
				uni.showToast({
					title: '加载失败',
					icon: 'none'
				})
			} finally {
				this.loading = false
			}
		},
		
		// 加载统计数据
		async loadStats() {
			try {
				const res = await api.getUserInfo()
				if (res.code === 0 && res.data) {
					this.stats = {
						totalDiaries: res.data.totalDiaries || 0,
						totalWords: res.data.totalWords || 0,
						streakDays: res.data.streakDays || 0
					}
				}
			} catch (e) {
				console.error('加载统计数据失败:', e)
			}
		},
		
		loadMore() {
			this.loadDiaries()
		},
		
		goBack() {
			uni.navigateBack()
		},
		
		goWrite() {
			uni.switchTab({
				url: '/pages/write-diary/write-diary'
			})
		},
		
		viewDiary(diary) {
			console.log('查看日记详情 - diary:', diary)
			const diaryId = diary.id
			console.log('日记ID:', diaryId, '类型:', typeof diaryId)
			uni.navigateTo({
				url: `/pages/diary-detail/diary-detail?id=${diaryId}`
			})
		},
		
		showSearch() {
			uni.showToast({
				title: '搜索功能开发中',
				icon: 'none'
			})
		},
		
		showFilter() {
			uni.showActionSheet({
				itemList: ['按日期筛选', '按心情筛选', '按天气筛选'],
				success: (res) => {
					switch (res.tapIndex) {
						case 0:
							this.selectDate()
							break
						case 1:
							this.selectMood()
							break
						case 2:
							this.selectWeather()
							break
					}
				}
			})
		},
		
		selectDate() {
			uni.showToast({
				title: '日期筛选功能开发中',
				icon: 'none'
			})
		},
		
		selectMood() {
			uni.showToast({
				title: '心情筛选功能开发中',
				icon: 'none'
			})
		},
		
		selectWeather() {
			uni.showToast({
				title: '天气筛选功能开发中',
				icon: 'none'
			})
		},
		
		formatDay(dateStr) {
			if (!dateStr) return ''
			const date = new Date(dateStr)
			return date.getDate().toString().padStart(2, '0')
		},
		
		formatWeekday(dateStr) {
			if (!dateStr) return ''
			const weekdays = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
			const date = new Date(dateStr)
			return weekdays[date.getDay()]
		},
		
		formatTime(dateStr) {
			if (!dateStr) return ''
			const date = new Date(dateStr)
			const hours = date.getHours().toString().padStart(2, '0')
			const minutes = date.getMinutes().toString().padStart(2, '0')
			return `${hours}:${minutes}`
		},
		
		getWeatherIcon(weather) {
			const icons = {
				sunny: '☀️',
				cloudy: '☁️',
				rainy: '🌧️',
				snowy: '❄️',
				windy: '🌬️'
			}
			return icons[weather] || '☀️'
		},
		
		getMoodIcon(mood) {
			const icons = {
				happy: '😊',
				calm: '😌',
				sad: '😔',
				energetic: '⚡',
				thoughtful: '🤔'
			}
			return icons[mood] || '😊'
		},
		
		getExcerpt(content) {
			if (!content) return ''
			if (content.length <= 50) {
				return content
			}
			return content.slice(0, 50) + '...'
		}
	}
}
</script>

<style scoped>
.page-container {
	min-height: 100vh;
	background: linear-gradient(135deg, #e0e7ff 0%, #d1e0ff 25%, #e8d5ff 50%, #ffd5e5 75%, #ffe8d5 100%);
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
}

.back-btn {
	width: 60rpx;
	height: 60rpx;
	display: flex;
	align-items: center;
	justify-content: center;
}

.back-icon {
	font-size: 40rpx;
	color: #1a1a2e;
}

.page-title {
	font-size: 36rpx;
	font-weight: 600;
	color: #1a1a2e;
}

.top-actions {
	display: flex;
	gap: 20rpx;
}

.action-btn {
	width: 60rpx;
	height: 60rpx;
	display: flex;
	align-items: center;
	justify-content: center;
}

.action-icon {
	font-size: 32rpx;
}

/* Stats Section */
.stats-section {
	display: flex;
	justify-content: space-around;
	padding: 30rpx;
	margin: 20rpx 30rpx;
	background: rgba(255, 255, 255, 0.8);
	border-radius: 20rpx;
	backdrop-filter: blur(10px);
}

.stat-item {
	display: flex;
	flex-direction: column;
	align-items: center;
}

.stat-number {
	font-size: 40rpx;
	font-weight: 700;
	color: #4a90e2;
}

.stat-label {
	font-size: 24rpx;
	color: #666;
	margin-top: 8rpx;
}

/* Month Header */
.month-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 30rpx;
}

.month-title {
	font-size: 48rpx;
	font-weight: 700;
	color: #1a1a2e;
	display: block;
}

.month-subtitle {
	font-size: 24rpx;
	color: #666;
	margin-top: 8rpx;
	display: block;
}

/* Loading & Empty States */
.loading-container,
.empty-container {
	padding: 100rpx 60rpx;
	text-align: center;
}

.loading-text {
	font-size: 28rpx;
	color: #999;
}

.empty-icon {
	font-size: 80rpx;
	display: block;
	margin-bottom: 30rpx;
}

.empty-title {
	font-size: 32rpx;
	font-weight: 600;
	color: #333;
	display: block;
	margin-bottom: 16rpx;
}

.empty-subtitle {
	font-size: 26rpx;
	color: #999;
	display: block;
	margin-bottom: 40rpx;
}

.write-btn {
	background: linear-gradient(135deg, #4a90e2 0%, #357abd 100%);
	color: #fff;
	border-radius: 50rpx;
	padding: 24rpx 60rpx;
	font-size: 30rpx;
	border: none;
}

.write-btn::after {
	border: none;
}

/* Cards Grid */
.cards-grid {
	display: grid;
	grid-template-columns: repeat(2, 1fr);
	gap: 20rpx;
	padding: 0 30rpx;
}

.diary-card {
	background: rgba(255, 255, 255, 0.9);
	border-radius: 24rpx;
	padding: 24rpx;
	box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.08);
	backdrop-filter: blur(10px);
}

.card-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 16rpx;
}

.card-date {
	display: flex;
	flex-direction: column;
}

.date-number {
	font-size: 36rpx;
	font-weight: 700;
	color: #1a1a2e;
}

.date-week {
	font-size: 22rpx;
	color: #999;
}

.card-tags {
	display: flex;
	gap: 12rpx;
}

.tag-icon {
	font-size: 28rpx;
}

.card-image {
	width: 100%;
	height: 200rpx;
	border-radius: 16rpx;
	margin-bottom: 16rpx;
}

.card-content {
	margin-bottom: 16rpx;
}

.card-excerpt {
	font-size: 26rpx;
	color: #333;
	line-height: 1.5;
	display: -webkit-box;
	-webkit-line-clamp: 3;
	-webkit-box-orient: vertical;
	overflow: hidden;
}

.card-footer {
	display: flex;
	justify-content: space-between;
	align-items: center;
}

.tag {
	font-size: 22rpx;
	color: #4a90e2;
	background: rgba(74, 144, 226, 0.1);
	padding: 6rpx 16rpx;
	border-radius: 20rpx;
}

.time {
	font-size: 22rpx;
	color: #999;
}

/* Load More */
.loading-more,
.no-more {
	text-align: center;
	padding: 40rpx;
}

.no-more-text {
	font-size: 24rpx;
	color: #999;
}

/* Floating Write Button */
.floating-write-btn {
	position: fixed;
	bottom: 60rpx;
	right: 40rpx;
	width: 100rpx;
	height: 100rpx;
	background: linear-gradient(135deg, #4a90e2 0%, #357abd 100%);
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 8rpx 24rpx rgba(74, 144, 226, 0.4);
	z-index: 1000;
}

.write-icon {
	font-size: 40rpx;
}
</style>
