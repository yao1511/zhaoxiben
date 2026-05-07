<template>
	<view class="page-container">
		<!-- Status Bar Placeholder -->
		<view class="status-bar" :style="{ height: statusBarHeight + 'px' }"></view>
		<!-- Top Bar -->
		<view class="top-bar">
			<view class="back-btn" @click="goBack">
				<text class="back-icon">←</text>
			</view>
			<text class="page-title">日记详情</text>
			<view class="top-actions">
				<view class="action-btn" @click="shareDiary">
					<text class="action-icon">↗️</text>
				</view>
				<view class="action-btn" @click="showMoreActions">
					<text class="action-icon">⋮</text>
				</view>
			</view>
		</view>

		<scroll-view class="main-content" scroll-y>
			<!-- Loading State -->
			<view v-if="loading" class="loading-container">
				<text class="loading-text">加载中...</text>
			</view>

			<!-- Diary Content -->
			<view v-else-if="diary" class="diary-container">
				<!-- Date Header -->
				<view class="date-header">
					<text class="date-day">{{ formatDay(diary.createTime) }}</text>
					<view class="date-info">
						<text class="date-week">{{ formatWeekday(diary.createTime) }}</text>
						<text class="date-full">{{ formatFullDate(diary.createTime) }}</text>
					</view>
				</view>

				<!-- Weather & Mood -->
				<view class="tags-row">
					<view class="tag-item">
						<text class="tag-icon">{{ getWeatherIcon(diary.weather) }}</text>
						<text class="tag-text">{{ getWeatherText(diary.weather) }}</text>
					</view>
					<view class="tag-item">
						<text class="tag-icon">{{ getMoodIcon(diary.mood) }}</text>
						<text class="tag-text">{{ getMoodText(diary.mood) }}</text>
					</view>
				</view>

				<!-- Images -->
				<view v-if="hasImages" class="images-section">
					<scroll-view scroll-x class="images-scroll">
						<view class="images-list">
							<view 
								v-for="(img, index) in processedImages" 
								:key="index"
								class="image-wrapper"
							>
								<image 
									class="diary-image"
									:src="img"
									mode="aspectFill"
									@click="previewImage(index)"
									@error="onImageError(index)"
								></image>
							</view>
						</view>
					</scroll-view>
				</view>
				<view v-else class="no-images-debug">
					<text class="debug-text">暂无图片 (images: {{ diary.images }}, hasImages: {{ hasImages }})</text>
				</view>

				<!-- Content -->
				<view class="content-section">
					<text class="diary-content">{{ diary.content }}</text>
				</view>

				<!-- Voice -->
				<view v-if="diary.voiceUrl" class="voice-section">
					<view class="voice-player" @click="playVoice">
						<text class="voice-icon">{{ isPlaying ? '⏸️' : '▶️' }}</text>
						<text class="voice-text">语音记录</text>
						<text class="voice-duration">{{ voiceDuration }}</text>
					</view>
				</view>

				<!-- Tags -->
				<view v-if="diary.tags && diary.tags.length > 0" class="tags-section">
					<text 
						v-for="(tag, index) in diary.tags" 
						:key="index"
						class="diary-tag"
					># {{ tag }}</text>
				</view>

				<!-- Stats -->
				<view class="stats-section">
					<text class="stats-text">{{ diary.wordCount || diary.content.length }} 字</text>
					<text class="stats-text">·</text>
					<text class="stats-text">{{ formatTime(diary.createTime) }}</text>
				</view>
			</view>

			<!-- Empty State -->
			<view v-else class="empty-container">
				<text class="empty-icon">📝</text>
				<text class="empty-title">日记不存在</text>
				<text class="empty-subtitle">该日记可能已被删除</text>
			</view>

			<!-- Bottom Spacer -->
			<view style="height: 160rpx;" />
		</scroll-view>

		<!-- Bottom Actions -->
		<view v-if="diary" class="bottom-actions">
			<view class="action-btn-large edit" @click="editDiary">
				<text class="btn-icon">✏️</text>
				<text class="btn-text">编辑</text>
			</view>
			<view class="action-btn-large delete" @click="deleteDiary">
				<text class="btn-icon">🗑️</text>
				<text class="btn-text">删除</text>
			</view>
		</view>
	</view>
</template>

<script>
import api, { getFullImageUrl } from '@/utils/api.js'

export default {
	data() {
		return {
			diaryId: '',
			diary: null,
			loading: true,
			isPlaying: false,
			voiceDuration: '00:00',
			statusBarHeight: 0
		}
	},
	computed: {
		hasImages() {
			return this.diary && this.diary.images && Array.isArray(this.diary.images) && this.diary.images.length > 0
		},
		// 处理后的图片列表（补全 URL）
		processedImages() {
			if (!this.diary || !this.diary.images) return []
			return this.diary.images.map(img => getFullImageUrl(img))
		}
	},
	onLoad(options) {
		// 获取状态栏高度
		const systemInfo = uni.getSystemInfoSync()
		this.statusBarHeight = systemInfo.statusBarHeight || 0
		
		console.log('详情页 onLoad - options:', options)
		
		if (options.id) {
			// ID 作为字符串处理，避免精度丢失
			this.diaryId = String(options.id)
			console.log('日记ID:', this.diaryId, '原始ID:', options.id)
			this.loadDiaryDetail()
		} else {
			this.loading = false
			uni.showToast({
				title: '日记ID不存在',
				icon: 'none'
			})
		}
	},
	methods: {
		async loadDiaryDetail() {
			this.loading = true
			try {
				console.log('加载日记详情 - diaryId:', this.diaryId)
				const res = await api.getDiaryDetail(this.diaryId)
				console.log('加载日记详情响应:', res)
				if (res.code === 0) {
					this.diary = res.data
					console.log('日记数据:', this.diary)
					console.log('图片列表:', this.diary.images)
				} else {
					throw new Error(res.message)
				}
			} catch (e) {
				console.error('加载日记失败:', e)
				uni.showToast({
					title: e.message || '加载失败',
					icon: 'none'
				})
			} finally {
				this.loading = false
			}
		},
		
		goBack() {
			uni.navigateBack()
		},
		
		shareDiary() {
			uni.showShareMenu({
				withShareTicket: true
			})
		},
		
		showMoreActions() {
			uni.showActionSheet({
				itemList: ['导出', '分享'],
				success: (res) => {
					console.log('选择了:', res.tapIndex)
				}
			})
		},
		
		editDiary() {
			// 将编辑数据存储在本地，然后在 write-diary 页面读取
			uni.setStorageSync('edit_diary_id', this.diaryId)
			uni.setStorageSync('edit_diary_mode', 'edit')
			uni.setStorageSync('edit_diary_data', JSON.stringify(this.diary))
			uni.switchTab({
				url: '/pages/write-diary/write-diary'
			})
		},
		
		deleteDiary() {
			uni.showModal({
				title: '确认删除',
				content: '删除后无法恢复，确定要删除这篇日记吗？',
				confirmColor: '#e74c3c',
				success: async (res) => {
					if (res.confirm) {
						try {
							const result = await api.deleteDiary(this.diaryId)
							if (result.code === 0) {
								uni.showToast({
									title: '删除成功',
									icon: 'success'
								})
								setTimeout(() => {
									uni.navigateBack()
								}, 1500)
							}
						} catch (e) {
							uni.showToast({
								title: e.message || '删除失败',
								icon: 'none'
							})
						}
					}
				}
			})
		},
		
		previewImage(index) {
			uni.previewImage({
				current: this.processedImages[index],
				urls: this.processedImages
			})
		},
		
		onImageError(index) {
			const imgUrl = this.processedImages[index]
			console.error('图片加载失败 - index:', index, 'url:', imgUrl)
		},
		
		playVoice() {
			this.isPlaying = !this.isPlaying
			uni.showToast({
				title: '语音播放功能开发中',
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
		
		formatFullDate(dateStr) {
			if (!dateStr) return ''
			const date = new Date(dateStr)
			const year = date.getFullYear()
			const month = (date.getMonth() + 1).toString().padStart(2, '0')
			return `${year}年${month}月`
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
		
		getWeatherText(weather) {
			const texts = {
				sunny: '晴天',
				cloudy: '多云',
				rainy: '雨天',
				snowy: '雪天',
				windy: '微风'
			}
			return texts[weather] || '晴天'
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
		
		getMoodText(mood) {
			const texts = {
				happy: '开心',
				calm: '平静',
				sad: '难过',
				energetic: '活力',
				thoughtful: '思索'
			}
			return texts[mood] || '开心'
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

/* Main Content */
.main-content {
	height: calc(100vh - 88rpx - var(--status-bar-height, 0px));
}

/* Loading & Empty States */
.loading-container,
.empty-container {
	padding: 200rpx 60rpx;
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
}

/* Diary Container */
.diary-container {
	padding: 40rpx 30rpx;
}

/* Date Header */
.date-header {
	display: flex;
	align-items: center;
	gap: 24rpx;
	margin-bottom: 30rpx;
}

.date-day {
	font-size: 72rpx;
	font-weight: 700;
	color: #4a90e2;
	line-height: 1;
}

.date-info {
	display: flex;
	flex-direction: column;
}

.date-week {
	font-size: 32rpx;
	font-weight: 600;
	color: #1a1a2e;
}

.date-full {
	font-size: 24rpx;
	color: #999;
	margin-top: 4rpx;
}

/* Tags Row */
.tags-row {
	display: flex;
	gap: 20rpx;
	margin-bottom: 30rpx;
}

.tag-item {
	display: flex;
	align-items: center;
	gap: 12rpx;
	background: rgba(255, 255, 255, 0.8);
	padding: 16rpx 24rpx;
	border-radius: 50rpx;
}

.tag-icon {
	font-size: 32rpx;
}

.tag-text {
	font-size: 26rpx;
	color: #333;
}

/* Images Section */
.images-section {
	margin-bottom: 30rpx;
}

.images-scroll {
	white-space: nowrap;
}

.images-list {
	display: flex;
	gap: 16rpx;
}

.diary-image {
	width: 300rpx;
	height: 300rpx;
	border-radius: 20rpx;
}

.image-wrapper {
	display: flex;
	flex-direction: column;
	align-items: center;
}

.image-debug {
	font-size: 20rpx;
	color: #999;
	margin-top: 8rpx;
	max-width: 300rpx;
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
}

/* Content Section */
.content-section {
	background: rgba(255, 255, 255, 0.9);
	border-radius: 24rpx;
	padding: 40rpx;
	margin-bottom: 30rpx;
}

.diary-content {
	font-size: 32rpx;
	line-height: 1.8;
	color: #333;
}

/* Voice Section */
.voice-section {
	margin-bottom: 30rpx;
}

.voice-player {
	display: flex;
	align-items: center;
	gap: 20rpx;
	background: rgba(255, 255, 255, 0.9);
	padding: 30rpx;
	border-radius: 20rpx;
}

.voice-icon {
	font-size: 40rpx;
}

.voice-text {
	flex: 1;
	font-size: 28rpx;
	color: #333;
}

.voice-duration {
	font-size: 24rpx;
	color: #999;
}

/* Tags Section */
.tags-section {
	display: flex;
	flex-wrap: wrap;
	gap: 16rpx;
	margin-bottom: 30rpx;
}

.diary-tag {
	background: rgba(74, 144, 226, 0.1);
	color: #4a90e2;
	padding: 12rpx 24rpx;
	border-radius: 30rpx;
	font-size: 24rpx;
}

/* Stats Section */
.stats-section {
	display: flex;
	align-items: center;
	gap: 16rpx;
	padding: 0 10rpx;
}

.stats-text {
	font-size: 24rpx;
	color: #999;
}

/* Debug */
.no-images-debug {
	padding: 20rpx;
	background: rgba(255, 0, 0, 0.05);
	border-radius: 12rpx;
	margin-bottom: 30rpx;
}

.debug-text {
	font-size: 24rpx;
	color: #999;
}

/* Bottom Actions */
.bottom-actions {
	position: fixed;
	bottom: 0;
	left: 0;
	right: 0;
	display: flex;
	padding: 30rpx;
	gap: 20rpx;
	background: rgba(255, 255, 255, 0.95);
	backdrop-filter: blur(20px);
	border-top: 1rpx solid rgba(0, 0, 0, 0.05);
}

.action-btn-large {
	flex: 1;
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 12rpx;
	padding: 24rpx 0;
	border-radius: 16rpx;
}

.action-btn-large.edit {
	background: linear-gradient(135deg, #4a90e2 0%, #357abd 100%);
}

.action-btn-large.delete {
	background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
}

.btn-icon {
	font-size: 32rpx;
}

.btn-text {
	font-size: 28rpx;
	color: #fff;
	font-weight: 600;
}
</style>
