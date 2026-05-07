<template>
	<view class="tab-bar-container">
		<view 
			class="tab-item" 
			:class="{ active: currentPath === '/pages/write-diary/write-diary' }"
			@click="switchTab('/pages/write-diary/write-diary')"
		>
			<text class="tab-icon">✏️</text>
			<text class="tab-text">写日记</text>
		</view>
		<view 
			class="tab-item" 
			:class="{ active: currentPath === '/pages/ai-assistant/ai-assistant' }"
			@click="switchTab('/pages/ai-assistant/ai-assistant')"
		>
			<text class="tab-icon">✨</text>
			<text class="tab-text">AI助手</text>
		</view>
		<view 
			class="tab-item" 
			:class="{ active: currentPath === '/pages/profile/profile' }"
			@click="switchTab('/pages/profile/profile')"
		>
			<text class="tab-icon">👤</text>
			<text class="tab-text">个人中心</text>
		</view>
	</view>
</template>

<script>
export default {
	name: 'TabBar',
	props: {
		currentPath: {
			type: String,
			default: '/pages/write-diary/write-diary'
		}
	},
	methods: {
		switchTab(path) {
			uni.switchTab({
				url: path
			})
		}
	}
}
</script>

<style scoped>
.tab-bar-container {
	position: fixed;
	bottom: 0;
	left: 0;
	right: 0;
	height: 100rpx;
	background: rgba(249, 249, 251, 0.95);
	backdrop-filter: blur(20px);
	-webkit-backdrop-filter: blur(20px);
	border-top-left-radius: 40rpx;
	border-top-right-radius: 40rpx;
	box-shadow: 0 -8rpx 24rpx rgba(0, 0, 0, 0.05);
	display: flex;
	justify-content: space-around;
	align-items: center;
	padding-bottom: constant(safe-area-inset-bottom);
	padding-bottom: env(safe-area-inset-bottom);
	z-index: 999;
}

.tab-item {
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	padding: 16rpx 32rpx;
	transition: all 0.3s ease;
}

.tab-item.active .tab-icon {
	color: #954931;
	transform: scale(1.1);
}

.tab-item.active .tab-text {
	color: #954931;
	font-weight: 600;
}

.tab-icon {
	font-size: 40rpx;
	margin-bottom: 4rpx;
	transition: all 0.3s ease;
}

.tab-text {
	font-size: 20rpx;
	color: #777b7f;
	font-family: 'Manrope', sans-serif;
	transition: all 0.3s ease;
}
</style>
