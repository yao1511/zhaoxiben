<template>
	<view class="page-container">
		<!-- 顶部导航 -->
		<view class="nav-bar" :style="{ paddingTop: statusBarHeight + 'px' }">
			<view class="nav-content">
				<view class="back-btn" @click="goBack">
					<text class="back-icon">←</text>
				</view>
				<text class="page-title">情绪周报</text>
				<view class="placeholder"></view>
			</view>
		</view>

		<!-- 加载状态 -->
		<view v-if="isLoading" class="loading-container">
			<view class="loading-spinner"></view>
			<text class="loading-text">正在分析你的情绪...</text>
		</view>

		<!-- 内容区域 -->
		<scroll-view v-else class="content" scroll-y>
			<!-- 日期范围 -->
			<view class="date-range">
				<text class="date-text">{{ dateRange }}</text>
			</view>

			<!-- 情绪概览卡片 -->
			<view class="overview-card">
				<view class="overview-header">
					<text class="overview-title">本周情绪概览</text>
					<text class="mood-emoji">{{ overallMood.emoji }}</text>
				</view>
				<view class="mood-tags">
					<view 
						v-for="(tag, index) in moodTags" 
						:key="index"
						class="mood-tag"
						:class="tag.type"
					>
						<text class="tag-text">{{ tag.name }}</text>
					</view>
				</view>
				<text class="overview-desc">{{ overallMood.description }}</text>
			</view>

			<!-- 情绪趋势图 -->
			<view class="chart-card">
				<text class="card-title">情绪变化趋势</text>
				<view class="chart-container">
					<view class="chart-line">
						<view 
							v-for="(day, index) in weeklyData" 
							:key="index"
							class="chart-bar"
							:style="{ height: day.score + '%', backgroundColor: day.color }"
						>
							<text class="bar-emoji">{{ day.emoji }}</text>
						</view>
					</view>
					<view class="chart-labels">
						<text 
							v-for="(day, index) in weeklyData" 
							:key="index"
							class="day-label"
						>{{ day.day }}</text>
					</view>
				</view>
			</view>

			<!-- 日记摘录 -->
			<view class="excerpts-card">
				<text class="card-title">本周精彩时刻</text>
				<view 
					v-for="(excerpt, index) in excerpts" 
					:key="index"
					class="excerpt-item"
				>
					<view class="excerpt-header">
						<text class="excerpt-date">{{ excerpt.date }}</text>
						<text class="excerpt-mood">{{ excerpt.mood }}</text>
					</view>
					<text class="excerpt-content">{{ excerpt.content }}</text>
				</view>
			</view>

			<!-- AI 建议 -->
			<view class="suggestion-card">
				<view class="suggestion-header">
					<text class="suggestion-icon">💡</text>
					<text class="card-title">AI 建议</text>
				</view>
				<text class="suggestion-content">{{ aiSuggestion }}</text>
			</view>

			<!-- 底部安全区域 -->
			<view class="safe-area"></view>
		</scroll-view>
	</view>
</template>

<script>
import api from '@/utils/api.js'

export default {
	data() {
		return {
			statusBarHeight: 0,
			isLoading: true,
			dateRange: '',
			overallMood: {
				emoji: '😊',
				description: ''
			},
			moodTags: [],
			weeklyData: [],
			excerpts: [],
			aiSuggestion: ''
		}
	},
	onLoad() {
		// 获取状态栏高度
		const systemInfo = uni.getSystemInfoSync()
		this.statusBarHeight = systemInfo.statusBarHeight || 0

		// 加载情绪周报数据
		this.loadMoodWeekly()
	},
	methods: {
		goBack() {
			uni.navigateBack()
		},

		async loadMoodWeekly() {
			this.isLoading = true
			try {
				// 调用后端 API 获取情绪周报
				const res = await api.getMoodWeekly()
				
				if (res.code === 0 && res.data) {
					const data = res.data
					
					// 设置日期范围
					this.dateRange = data.dateRange || this.getDefaultDateRange()
					
					// 设置情绪概览
					this.overallMood = data.overallMood || {
						emoji: '😊',
						description: '本周整体情绪平稳，保持积极的生活态度'
					}
					
					// 设置情绪标签
					this.moodTags = data.moodTags || [
						{ name: '积极', type: 'positive' },
						{ name: '平静', type: 'neutral' },
						{ name: '充实', type: 'positive' }
					]
					
					// 设置周数据
					this.weeklyData = data.weeklyData || this.getDefaultWeeklyData()
					
					// 设置日记摘录
					this.excerpts = data.excerpts || []
					
					// 设置 AI 建议
					this.aiSuggestion = data.suggestion || '继续保持良好的生活习惯，多记录美好时刻。'
				} else {
					// 使用默认数据
					this.setDefaultData()
				}
			} catch (e) {
				console.error('加载情绪周报失败:', e)
				// 使用默认数据，不显示错误提示
				this.setDefaultData()
			} finally {
				this.isLoading = false
			}
		},

		getDefaultDateRange() {
			const end = new Date()
			const start = new Date()
			start.setDate(start.getDate() - 6)
			return `${this.formatDate(start)} - ${this.formatDate(end)}`
		},

		formatDate(date) {
			return `${date.getMonth() + 1}月${date.getDate()}日`
		},

		getDefaultWeeklyData() {
			const days = ['周一', '周二', '周三', '周四', '周五', '周六', '周日']
			const emojis = ['😊', '😌', '😄', '😔', '😊', '😎', '😌']
			const colors = ['#4CAF50', '#8BC34A', '#4CAF50', '#FFC107', '#4CAF50', '#2196F3', '#8BC34A']
			const scores = [80, 65, 90, 45, 75, 85, 70]
			
			return days.map((day, index) => ({
				day,
				emoji: emojis[index],
				color: colors[index],
				score: scores[index]
			}))
		},

		setDefaultData() {
			this.dateRange = this.getDefaultDateRange()
			this.overallMood = {
				emoji: '😊',
				description: '本周整体情绪平稳，保持积极的生活态度。工作学习充实，生活节奏良好。'
			}
			this.moodTags = [
				{ name: '积极', type: 'positive' },
				{ name: '平静', type: 'neutral' },
				{ name: '充实', type: 'positive' }
			]
			this.weeklyData = this.getDefaultWeeklyData()
			this.excerpts = [
				{
					date: '12月18日',
					mood: '😄',
					content: '今天完成了一个重要的项目，感觉特别有成就感。团队的配合也很默契，一切都进行得很顺利。'
				},
				{
					date: '12月20日',
					mood: '😔',
					content: '今天遇到了一些挫折，但和朋友聊过之后心情好多了。有时候倾诉真的很重要。'
				}
			]
			this.aiSuggestion = '根据你的日记记录，建议你保持目前的积极状态。遇到困难时多和朋友交流，同时也要注意休息，保持工作与生活的平衡。'
		}
	}
}
</script>

<style scoped>
.page-container {
	min-height: 100vh;
	background: linear-gradient(180deg, #FFF5F0 0%, #FFFFFF 100%);
}

/* 导航栏 */
.nav-bar {
	background: rgba(255, 255, 255, 0.9);
	backdrop-filter: blur(20px);
	border-bottom: 1rpx solid rgba(0, 0, 0, 0.05);
}

.nav-content {
	height: 88rpx;
	display: flex;
	align-items: center;
	justify-content: space-between;
	padding: 0 30rpx;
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
	color: #333;
}

.page-title {
	font-size: 36rpx;
	font-weight: 700;
	color: #333;
}

.placeholder {
	width: 60rpx;
}

/* 加载状态 */
.loading-container {
	position: fixed;
	top: 50%;
	left: 50%;
	transform: translate(-50%, -50%);
	display: flex;
	flex-direction: column;
	align-items: center;
}

.loading-spinner {
	width: 80rpx;
	height: 80rpx;
	border: 6rpx solid #f3f3f3;
	border-top: 6rpx solid #FF9A8B;
	border-radius: 50%;
	animation: spin 1s linear infinite;
}

@keyframes spin {
	0% { transform: rotate(0deg); }
	100% { transform: rotate(360deg); }
}

.loading-text {
	margin-top: 20rpx;
	font-size: 28rpx;
	color: #666;
}

/* 内容区域 */
.content {
	padding: 30rpx;
	box-sizing: border-box;
}

.date-range {
	text-align: center;
	margin-bottom: 30rpx;
}

.date-text {
	font-size: 26rpx;
	color: #999;
}

/* 概览卡片 */
.overview-card {
	background: white;
	border-radius: 24rpx;
	padding: 40rpx;
	margin-bottom: 30rpx;
	box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.05);
	width: 100%;
	box-sizing: border-box;
}

.overview-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 24rpx;
}

.overview-title {
	font-size: 32rpx;
	font-weight: 700;
	color: #333;
}

.mood-emoji {
	font-size: 60rpx;
}

.mood-tags {
	display: flex;
	flex-wrap: wrap;
	gap: 16rpx;
	margin-bottom: 24rpx;
}

.mood-tag {
	padding: 12rpx 24rpx;
	border-radius: 30rpx;
	font-size: 26rpx;
}

.mood-tag.positive {
	background: #E8F5E9;
	color: #4CAF50;
}

.mood-tag.neutral {
	background: #FFF3E0;
	color: #FF9800;
}

.mood-tag.negative {
	background: #FFEBEE;
	color: #F44336;
}

.overview-desc {
	font-size: 28rpx;
	color: #666;
	line-height: 1.6;
}

/* 图表卡片 */
.chart-card {
	background: white;
	border-radius: 24rpx;
	padding: 40rpx;
	margin-bottom: 30rpx;
	box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.05);
	width: 100%;
	box-sizing: border-box;
}

.card-title {
	font-size: 30rpx;
	font-weight: 700;
	color: #333;
	margin-bottom: 30rpx;
	display: block;
}

.chart-container {
	padding: 20rpx 0;
}

.chart-line {
	display: flex;
	justify-content: space-between;
	align-items: flex-end;
	height: 200rpx;
	padding-bottom: 20rpx;
}

.chart-bar {
	width: 80rpx;
	border-radius: 16rpx 16rpx 0 0;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: flex-start;
	padding-top: 20rpx;
	transition: all 0.3s;
}

.bar-emoji {
	font-size: 32rpx;
}

.chart-labels {
	display: flex;
	justify-content: space-between;
	padding-top: 16rpx;
}

.day-label {
	width: 80rpx;
	text-align: center;
	font-size: 24rpx;
	color: #999;
}

/* 摘录卡片 */
.excerpts-card {
	background: white;
	border-radius: 24rpx;
	padding: 40rpx;
	margin-bottom: 30rpx;
	box-shadow: 0 4rpx 20rpx rgba(0, 0, 0, 0.05);
	width: 100%;
	box-sizing: border-box;
}

.excerpt-item {
	padding: 30rpx 0;
	border-bottom: 1rpx solid #f0f0f0;
}

.excerpt-item:last-child {
	border-bottom: none;
}

.excerpt-header {
	display: flex;
	justify-content: space-between;
	align-items: center;
	margin-bottom: 16rpx;
}

.excerpt-date {
	font-size: 26rpx;
	color: #999;
}

.excerpt-mood {
	font-size: 32rpx;
}

.excerpt-content {
	font-size: 28rpx;
	color: #666;
	line-height: 1.6;
}

/* 建议卡片 */
.suggestion-card {
	background: linear-gradient(135deg, #FFF8E1 0%, #FFF3E0 100%);
	border-radius: 24rpx;
	padding: 40rpx;
	margin-bottom: 30rpx;
	width: 100%;
	box-sizing: border-box;
}

.suggestion-header {
	display: flex;
	align-items: center;
	gap: 16rpx;
	margin-bottom: 20rpx;
}

.suggestion-icon {
	font-size: 40rpx;
}

.suggestion-content {
	font-size: 28rpx;
	color: #666;
	line-height: 1.8;
}

.safe-area {
	height: 40rpx;
}
</style>
