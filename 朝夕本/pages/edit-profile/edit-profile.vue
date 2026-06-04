<template>
	<view class="page-container">
		<!-- TopAppBar -->
		<view class="top-bar">
			<view class="back-btn" @click="goBack">
				<text class="back-icon">←</text>
			</view>
			<text class="page-title">编辑资料</text>
			<view class="placeholder"></view>
		</view>

		<scroll-view class="main-content" scroll-y>
			<!-- Avatar Section -->
		<view class="avatar-section">
			<view class="avatar-container" @click="chooseAvatar">
				<image 
					class="avatar-image"
					:src="avatar || 'https://images.unsplash.com/photo-1494790108377-be9c29b29330?w=200&h=200&fit=crop&crop=face'"
					mode="aspectFill"
				></image>
				<view class="camera-btn">
					<text class="camera-icon">📷</text>
				</view>
			</view>
			<text class="avatar-hint">点击更换头像</text>
		</view>

			<!-- Form Fields -->
			<view class="form-section">
				<!-- Nickname -->
				<view class="form-group">
					<label class="form-label">昵称</label>
					<view class="form-input-container">
						<input 
							class="form-input"
							type="text"
							v-model="nickname"
							placeholder="输入您的昵称"
						/>
					</view>
				</view>

				<!-- Bio -->
				<view class="form-group">
					<label class="form-label">个人简介</label>
					<view class="form-input-container textarea-container">
						<textarea 
							class="form-textarea"
							v-model="bio"
							placeholder="在这里记录此刻的心情..."
							rows="3"
						></textarea>
					</view>
				</view>

				<!-- Gender & Birthday -->
				<view class="form-row">
					<view class="form-group half">
						<label class="form-label">性别</label>
						<view class="form-input-container select-container">
							<picker 
								mode="selector"
								:range="genderOptions"
								:value="genderIndex"
								@change="onGenderChange"
							>
								<text class="select-text">{{ genderOptions[genderIndex] }}</text>
							</picker>
							<text class="select-arrow">▼</text>
						</view>
					</view>
					<view class="form-group half">
						<label class="form-label">生日</label>
						<view class="form-input-container">
							<input 
								class="form-input"
								type="text"
								v-model="birthday"
								placeholder="YYYY-MM-DD"
							/>
						</view>
					</view>
				</view>

				<!-- Theme Settings -->
				<view class="form-group">
					<label class="form-label">时间流偏好</label>
					<view class="theme-grid">
						<view 
							class="theme-btn"
							:class="{ active: theme === 'morning' }"
							@click="selectTheme('morning')"
						>
							<text class="theme-icon">☀️</text>
							<text class="theme-text">晨曦</text>
						</view>
						<view 
							class="theme-btn"
							:class="{ active: theme === 'noon' }"
							@click="selectTheme('noon')"
						>
							<text class="theme-icon">🌞</text>
							<text class="theme-text">正午</text>
						</view>
						<view 
							class="theme-btn"
							:class="{ active: theme === 'evening' }"
							@click="selectTheme('evening')"
						>
							<text class="theme-icon">🌙</text>
							<text class="theme-text">暮色</text>
						</view>
					</view>
				</view>
			</view>
		</scroll-view>

		<!-- Save Button -->
		<view class="save-btn-container">
			<view class="save-btn" @click="saveProfile">
				<text class="save-btn-text">保存资料</text>
				<text class="save-icon">✓</text>
			</view>
		</view>
	</view>
</template>

<script>
import api from '@/utils/api.js'
import { BASE_URL } from '@/utils/config.js'

export default {
	data() {
		return {
			avatar: '',
			nickname: '',
			bio: '',
			genderOptions: ['保密', '男', '女'],
			genderIndex: 0,
			birthday: '',
			theme: 'morning',
			isLoading: false
		}
	},
	onLoad() {
		this.loadUserInfo()
	},
	methods: {
		goBack() {
			uni.navigateBack()
		},
		// 加载用户信息
		async loadUserInfo() {
			try {
				uni.showLoading({ title: '加载中...' })
				const res = await api.getUserInfo()
				if (res.code === 0 && res.data) {
					const user = res.data
					// 处理头像URL，确保是完整路径
					if (user.avatar) {
						this.avatar = user.avatar.startsWith('http') ? user.avatar : BASE_URL + user.avatar
					} else {
						this.avatar = ''
					}
					this.nickname = user.nickname || ''
					this.bio = user.signature || ''
					this.birthday = user.birthday || ''
					// 性别映射: 0=保密, 1=男, 2=女
					if (user.gender !== undefined && user.gender !== null) {
						this.genderIndex = user.gender
					}
				}
			} catch (e) {
				console.error('加载用户信息失败:', e)
				uni.showToast({
					title: '加载失败',
					icon: 'none'
				})
			} finally {
				uni.hideLoading()
			}
		},
		onGenderChange(e) {
			this.genderIndex = parseInt(e.detail.value)
		},
		selectTheme(theme) {
			this.theme = theme
		},
		// 选择头像
		chooseAvatar() {
			uni.chooseImage({
				count: 1,
				sizeType: ['compressed'],
				sourceType: ['album', 'camera'],
				success: (res) => {
					const tempFilePath = res.tempFilePaths[0]
					this.uploadAvatar(tempFilePath)
				}
			})
		},
		// 上传头像
		async uploadAvatar(filePath) {
			try {
				uni.showLoading({ title: '上传中...' })
				const token = uni.getStorageSync('token')
				
				console.log('开始上传头像...')
				console.log('上传地址:', BASE_URL + '/api/file/upload')
				console.log('Token:', token ? '已获取' : '未获取')
				
				uni.uploadFile({
					url: BASE_URL + '/api/file/upload',
					filePath: filePath,
					name: 'file',
					header: {
						'Authorization': token ? `Bearer ${token}` : ''
					},
					success: (res) => {
						console.log('上传响应:', res)
						const data = JSON.parse(res.data)
						if (data.code === 0) {
							// 拼接完整URL
							const url = data.data.url
							this.avatar = url.startsWith('http') ? url : BASE_URL + url
							console.log('头像URL:', this.avatar)
							uni.showToast({
								title: '上传成功',
								icon: 'success'
							})
						} else {
							console.error('上传失败:', data.message)
							uni.showToast({
								title: data.message || '上传失败',
								icon: 'none'
							})
						}
					},
					fail: (err) => {
						console.error('上传失败:', err)
						uni.showToast({
							title: '上传失败: ' + (err.errMsg || '网络错误'),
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
		// 保存资料
		async saveProfile() {
			if (this.isLoading) return
			
			// 表单验证
			if (!this.nickname.trim()) {
				uni.showToast({
					title: '请输入昵称',
					icon: 'none'
				})
				return
			}
			
			try {
				this.isLoading = true
				uni.showLoading({ title: '保存中...' })
				
				// 处理头像URL，保存时只保存相对路径
				let avatarPath = this.avatar
				if (avatarPath && avatarPath.startsWith(BASE_URL)) {
					avatarPath = avatarPath.replace(BASE_URL, '')
				}
				
				const data = {
					nickname: this.nickname.trim(),
					avatar: avatarPath,
					signature: this.bio.trim(),
					gender: this.genderIndex,
					birthday: this.birthday
				}
				
				console.log('保存用户资料:', data)
				
				const res = await api.updateUserInfo(data)
				if (res.code === 0) {
					uni.showToast({
						title: '保存成功',
						icon: 'success'
					})
					// 更新本地存储的用户信息
					const userInfo = uni.getStorageSync('userInfo') || {}
					userInfo.nickname = this.nickname
					userInfo.avatar = this.avatar
					uni.setStorageSync('userInfo', userInfo)
					
					setTimeout(() => {
						uni.navigateBack()
					}, 1500)
				} else {
					uni.showToast({
						title: res.message || '保存失败',
						icon: 'none'
					})
				}
			} catch (e) {
				console.error('保存失败:', e)
				uni.showToast({
					title: '保存失败',
					icon: 'none'
				})
			} finally {
				this.isLoading = false
				uni.hideLoading()
			}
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
.top-bar {
	position: fixed;
	top: 0;
	left: 0;
	right: 0;
	height: 88rpx;
	background: rgba(250, 250, 251, 0.6);
	backdrop-filter: blur(24px);
	-webkit-backdrop-filter: blur(24px);
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 0 30rpx;
	z-index: 100;
	box-shadow: 4rpx 4rpx 16rpx rgba(0,0,0,0.04), -4rpx -4rpx 16rpx rgba(255,255,255,1);
}

.back-btn {
	width: 80rpx;
	height: 80rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	transition: all 0.3s ease;
}

.back-btn:active {
	transform: scale(0.9);
}

.back-icon {
	font-size: 40rpx;
	color: #7c2d12;
}

.page-title {
	font-family: 'Manrope', sans-serif;
	font-size: 34rpx;
	font-weight: 600;
	color: #7c2d12;
}

.placeholder {
	width: 80rpx;
}

/* Main Content */
.main-content {
	padding-top: 108rpx;
	padding-left: 30rpx;
	padding-right: 30rpx;
	padding-bottom: 180rpx;
	height: 100vh;
	box-sizing: border-box;
}

/* Avatar Section */
.avatar-section {
	display: flex;
	flex-direction: column;
	align-items: center;
	margin-top: 40rpx;
	margin-bottom: 80rpx;
}

.avatar-container {
	position: relative;
	width: 200rpx;
	height: 200rpx;
}

.avatar-image {
	width: 200rpx;
	height: 200rpx;
	border-radius: 50%;
	border: 8rpx solid #ffffff;
	box-shadow: 8rpx 8rpx 16rpx rgba(0,0,0,0.04), -8rpx -8rpx 16rpx rgba(255,255,255,0.8);
}

.camera-btn {
	position: absolute;
	bottom: 8rpx;
	right: 8rpx;
	width: 96rpx;
	height: 96rpx;
	background: #954931;
	border-radius: 50%;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 4rpx 12rpx rgba(149, 73, 49, 0.3);
	transition: all 0.3s ease;
}

.camera-btn:active {
	transform: scale(0.9);
}

.camera-icon {
	font-size: 40rpx;
}

.avatar-hint {
	margin-top: 20rpx;
	font-size: 24rpx;
	font-weight: 600;
	color: #5c5f63;
	font-family: 'Manrope', sans-serif;
}

/* Form Section */
.form-section {
	display: flex;
	flex-direction: column;
	gap: 40rpx;
}

.form-group {
	display: flex;
	flex-direction: column;
}

.form-row {
	display: flex;
	gap: 20rpx;
}

.form-group.half {
	flex: 1;
}

.form-label {
	display: block;
	font-size: 20rpx;
	font-weight: 700;
	color: #5c5f63;
	text-transform: uppercase;
	letter-spacing: 2rpx;
	margin-bottom: 16rpx;
	padding-left: 20rpx;
}

.form-input-container {
	background: #f3f3f6;
	border-radius: 16rpx;
	padding: 24rpx 30rpx;
	box-shadow: inset 4rpx 4rpx 8rpx rgba(0,0,0,0.05), inset -4rpx -4rpx 8rpx rgba(255,255,255,0.9);
}

.form-input {
	width: 100%;
	font-size: 28rpx;
	color: #2f3336;
	font-weight: 500;
}

.textarea-container {
	padding: 24rpx 30rpx;
}

.form-textarea {
	width: 100%;
	font-size: 28rpx;
	color: #2f3336;
	font-weight: 500;
	resize: none;
}

/* Select */
.select-container {
	display: flex;
	justify-content: space-between;
	align-items: center;
}

.select-text {
	font-size: 28rpx;
	color: #2f3336;
	font-weight: 500;
}

.select-arrow {
	font-size: 20rpx;
	color: #afb2b6;
}

/* Theme Grid */
.theme-grid {
	display: grid;
	grid-template-columns: repeat(3, 1fr);
	gap: 16rpx;
}

.theme-btn {
	padding: 24rpx;
	border-radius: 16rpx;
	background: #ffffff;
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 12rpx;
	box-shadow: 4rpx 4rpx 8rpx rgba(0,0,0,0.04), -4rpx -4rpx 8rpx rgba(255,255,255,1);
	transition: all 0.3s ease;
	border: 2rpx solid transparent;
}

.theme-btn.active {
	background: #ffad94;
	border: 2rpx solid rgba(149, 73, 49, 0.1);
}

.theme-icon {
	font-size: 48rpx;
}

.theme-text {
	font-size: 22rpx;
	font-weight: 700;
	font-family: 'Manrope', sans-serif;
}

.theme-btn.active .theme-text {
	color: #692812;
}

/* Save Button */
.save-btn-container {
	position: fixed;
	bottom: 0;
	left: 0;
	right: 0;
	padding: 30rpx;
	padding-bottom: calc(30rpx + env(safe-area-inset-bottom));
	background: linear-gradient(to top, #f9f9fb 60%, rgba(249, 249, 251, 0) 100%);
}

.save-btn {
	width: 100%;
	background: #954931;
	color: #fff7f5;
	padding: 30rpx;
	border-radius: 50rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 16rpx;
	box-shadow: 8rpx 8rpx 16rpx rgba(0,0,0,0.08), -8rpx -8rpx 16rpx rgba(255,255,255,1);
	transition: all 0.3s ease;
}

.save-btn:active {
	transform: scale(0.98);
	opacity: 0.95;
}

.save-btn-text {
	font-size: 32rpx;
	font-weight: 700;
	font-family: 'Manrope', sans-serif;
	letter-spacing: 2rpx;
}

.save-icon {
	font-size: 36rpx;
}
</style>
