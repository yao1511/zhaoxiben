<template>
	<view class="page-container time-gradient-bg">
		<!-- Logo Section -->
		<view class="logo-section">
			<view class="logo-container">
				<text class="logo-icon">📔</text>
			</view>
			<text class="app-name">朝夕本</text>
			<text class="app-slogan">记录每一个值得珍藏的瞬间</text>
		</view>

		<!-- Login Section -->
		<view class="login-section">
			<view class="login-card">
				<text class="login-title">欢迎回来</text>
				<text class="login-subtitle">{{ isPasswordMode ? '使用账号密码登录' : '使用微信一键登录，开启你的日记之旅' }}</text>

				<!-- 账号密码登录表单 -->
				<view v-if="isPasswordMode" class="password-form">
					<view class="input-group">
						<text class="input-label">用户名</text>
						<input 
							class="input-field" 
							v-model="username" 
							placeholder="请输入用户名"
							maxlength="20"
						/>
					</view>
					<view class="input-group">
						<text class="input-label">密码</text>
						<input 
							class="input-field" 
							v-model="password" 
							placeholder="请输入密码"
							password
							maxlength="20"
						/>
					</view>
					<button 
						class="login-btn" 
						@click="passwordLogin"
						:loading="isLoading"
					>
						<text class="btn-text">登录</text>
					</button>
					<view class="switch-mode">
						<text class="link" @click="switchToRegister">还没有账号？立即注册</text>
					</view>
				</view>

				<!-- 注册表单 -->
				<view v-else-if="isRegisterMode" class="password-form">
					<view class="input-group">
						<text class="input-label">用户名</text>
						<input 
							class="input-field" 
							v-model="username" 
							placeholder="请输入用户名(3-20位)"
							maxlength="20"
						/>
					</view>
					<view class="input-group">
						<text class="input-label">密码</text>
						<input 
							class="input-field" 
							v-model="password" 
							placeholder="请输入密码(6-20位)"
							password
							maxlength="20"
						/>
					</view>
					<view class="input-group">
						<text class="input-label">昵称</text>
						<input 
							class="input-field" 
							v-model="nickname" 
							placeholder="请输入昵称(可选)"
							maxlength="20"
						/>
					</view>
					<button 
						class="login-btn" 
						@click="register"
						:loading="isLoading"
					>
						<text class="btn-text">注册</text>
					</button>
					<view class="switch-mode">
						<text class="link" @click="switchToLogin">已有账号？立即登录</text>
					</view>
				</view>

				<!-- 默认登录选项 -->
				<view v-else>
					<button 
						class="wechat-login-btn" 
						@click="wechatLogin"
						:loading="isLoading"
					>
						<text class="wechat-icon">💬</text>
						<text class="btn-text">微信一键登录</text>
					</button>

					<view class="divider">
						<view class="divider-line"></view>
						<text class="divider-text">或者</text>
						<view class="divider-line"></view>
					</view>

					<button 
						class="password-login-btn" 
						@click="switchToPasswordMode"
						:disabled="isLoading"
					>
						<text class="btn-text">账号密码登录</text>
					</button>

					<button 
						class="guest-btn" 
						@click="guestLogin"
						:disabled="isLoading"
					>
						<text class="btn-text">游客体验</text>
					</button>
				</view>
			</view>
		</view>

		<!-- Footer -->
		<view class="footer">
			<text class="agreement-text">
				登录即表示同意
				<text class="link" @click="showAgreement">《用户协议》</text>
				和
				<text class="link" @click="showPrivacy">《隐私政策》</text>
			</text>
		</view>
	</view>
</template>

<script>
import api from '@/utils/api.js'

export default {
	data() {
		return {
			isLoading: false,
			isPasswordMode: false,
			isRegisterMode: false,
			username: '',
			password: '',
			nickname: ''
		}
	},
	onLoad() {
		// 检查是否已登录
		this.checkLoginStatus()
	},
	methods: {
		// 检查登录状态
		async checkLoginStatus() {
			try {
				const token = uni.getStorageSync('token')
				if (token) {
					// 验证 token 是否有效，获取用户信息
					const res = await api.getUserInfo()
					if (res.code === 0) {
						// 保存用户信息
						uni.setStorageSync('userInfo', res.data)
						// 已登录，跳转到首页
						uni.switchTab({
							url: '/pages/write-diary/write-diary'
						})
					}
				}
			} catch (e) {
				console.error('检查登录状态失败:', e)
				// Token 无效，清除登录状态
				uni.removeStorageSync('token')
				uni.removeStorageSync('userId')
				uni.removeStorageSync('userInfo')
			}
		},

		// 微信登录
		async wechatLogin() {
			this.isLoading = true
			
			try {
				// #ifdef MP-WEIXIN
				// 获取微信登录凭证
				const loginRes = await uni.login({
					provider: 'weixin'
				})

				if (!loginRes || !loginRes.code) {
					throw new Error('微信登录失败')
				}

				// 调用后端微信登录接口
				const res = await api.wechatLogin(loginRes.code)
				this.handleLoginSuccess(res)
				// #endif

				// #ifndef MP-WEIXIN
				// 非微信小程序环境，使用游客登录
				await this.guestLogin()
				// #endif
			} catch (e) {
				console.error('登录失败:', e)
				uni.showToast({
					title: e.message || '登录失败',
					icon: 'none'
				})
			} finally {
				this.isLoading = false
			}
		},

		// 游客登录
		async guestLogin() {
			this.isLoading = true
			try {
				const res = await api.guestLogin()
				this.handleLoginSuccess(res)
			} catch (e) {
				console.error('游客登录失败:', e)
				uni.showToast({
					title: e.message || '登录失败',
					icon: 'none'
				})
			} finally {
				this.isLoading = false
			}
		},

		// 切换到账号密码登录
		switchToPasswordMode() {
			this.isPasswordMode = true
			this.isRegisterMode = false
		},

		// 切换到注册
		switchToRegister() {
			this.isPasswordMode = false
			this.isRegisterMode = true
			this.username = ''
			this.password = ''
		},

		// 切换到登录
		switchToLogin() {
			this.isPasswordMode = true
			this.isRegisterMode = false
			this.username = ''
			this.password = ''
			this.nickname = ''
		},

		// 账号密码登录
		async passwordLogin() {
			if (!this.username.trim()) {
				uni.showToast({ title: '请输入用户名', icon: 'none' })
				return
			}
			if (!this.password.trim()) {
				uni.showToast({ title: '请输入密码', icon: 'none' })
				return
			}

			this.isLoading = true
			try {
				const res = await api.passwordLogin(this.username.trim(), this.password)
				this.handleLoginSuccess(res)
			} catch (e) {
				console.error('登录失败:', e)
				uni.showToast({
					title: e.message || '登录失败',
					icon: 'none'
				})
			} finally {
				this.isLoading = false
			}
		},

		// 注册
		async register() {
			if (!this.username.trim()) {
				uni.showToast({ title: '请输入用户名', icon: 'none' })
				return
			}
			if (this.username.trim().length < 3) {
				uni.showToast({ title: '用户名至少3位', icon: 'none' })
				return
			}
			if (!this.password.trim()) {
				uni.showToast({ title: '请输入密码', icon: 'none' })
				return
			}
			if (this.password.trim().length < 6) {
				uni.showToast({ title: '密码至少6位', icon: 'none' })
				return
			}

			this.isLoading = true
			try {
				const res = await api.register(
					this.username.trim(),
					this.password,
					this.nickname.trim() || null
				)
				this.handleLoginSuccess(res)
			} catch (e) {
				console.error('注册失败:', e)
				uni.showToast({
					title: e.message || '注册失败',
					icon: 'none'
				})
			} finally {
				this.isLoading = false
			}
		},

		// 处理登录成功
		handleLoginSuccess(res) {
			if (res.code === 0) {
				const { token, userId, nickname, avatar } = res.data
				
				// 保存登录信息
				uni.setStorageSync('token', token)
				uni.setStorageSync('userId', userId)
				uni.setStorageSync('userInfo', { userId, nickname, avatar })
				
				uni.showToast({
					title: '登录成功',
					icon: 'success'
				})

				setTimeout(() => {
					uni.switchTab({
						url: '/pages/write-diary/write-diary'
					})
				}, 1500)
			} else {
				uni.showToast({
					title: res.message || '登录失败',
					icon: 'none'
				})
			}
		},

		// 显示用户协议
		showAgreement() {
			uni.showModal({
				title: '用户协议',
				content: '这里是用户协议内容...',
				showCancel: false
			})
		},

		// 显示隐私政策
		showPrivacy() {
			uni.showModal({
				title: '隐私政策',
				content: '这里是隐私政策内容...',
				showCancel: false
			})
		}
	}
}
</script>

<style scoped>
.page-container {
	min-height: 100vh;
	display: flex;
	flex-direction: column;
	padding: 60rpx 40rpx;
	box-sizing: border-box;
}

/* Logo Section */
.logo-section {
	flex: 1;
	display: flex;
	flex-direction: column;
	align-items: center;
	justify-content: center;
	padding-top: 80rpx;
}

.logo-container {
	width: 160rpx;
	height: 160rpx;
	background: rgba(255, 255, 255, 0.9);
	border-radius: 40rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 8rpx 32rpx rgba(31, 38, 135, 0.15);
	backdrop-filter: blur(10rpx);
	margin-bottom: 40rpx;
}

.logo-icon {
	font-size: 80rpx;
}

.app-name {
	font-size: 56rpx;
	font-weight: 700;
	color: #1a1a2e;
	margin-bottom: 16rpx;
	font-family: 'Be Vietnam Pro', sans-serif;
}

.app-slogan {
	font-size: 28rpx;
	color: #666;
	font-weight: 400;
}

/* Login Section */
.login-section {
	padding: 40rpx 0;
}

.login-card {
	background: rgba(255, 255, 255, 0.85);
	border-radius: 32rpx;
	padding: 48rpx 40rpx;
	box-shadow: 0 8rpx 32rpx rgba(31, 38, 135, 0.1);
	backdrop-filter: blur(20rpx);
	border: 1rpx solid rgba(255, 255, 255, 0.5);
}

.login-title {
	font-size: 40rpx;
	font-weight: 700;
	color: #1a1a2e;
	display: block;
	margin-bottom: 12rpx;
	text-align: center;
}

.login-subtitle {
	font-size: 26rpx;
	color: #666;
	display: block;
	margin-bottom: 48rpx;
	text-align: center;
}

/* WeChat Login Button */
.wechat-login-btn {
	background: linear-gradient(135deg, #07c160 0%, #05a050 100%);
	color: #fff;
	border-radius: 50rpx;
	padding: 28rpx 0;
	font-size: 32rpx;
	font-weight: 600;
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 16rpx;
	box-shadow: 0 8rpx 24rpx rgba(7, 193, 96, 0.3);
	border: none;
	margin-bottom: 32rpx;
}

.wechat-login-btn::after {
	border: none;
}

.wechat-login-btn:active {
	transform: scale(0.98);
}

.wechat-icon {
	font-size: 36rpx;
}

/* Divider */
.divider {
	display: flex;
	align-items: center;
	margin-bottom: 32rpx;
}

.divider-line {
	flex: 1;
	height: 1rpx;
	background: rgba(0, 0, 0, 0.1);
}

.divider-text {
	font-size: 24rpx;
	color: #999;
	padding: 0 24rpx;
}

/* Guest Button */
.guest-btn {
	background: rgba(255, 255, 255, 0.6);
	color: #666;
	border-radius: 50rpx;
	padding: 28rpx 0;
	font-size: 30rpx;
	font-weight: 500;
	border: 2rpx solid rgba(0, 0, 0, 0.1);
	margin-top: 24rpx;
}

.guest-btn::after {
	border: none;
}

.guest-btn:active {
	background: rgba(255, 255, 255, 0.8);
}

/* Password Login Button */
.password-login-btn {
	background: linear-gradient(135deg, #4a90e2 0%, #357abd 100%);
	color: #fff;
	border-radius: 50rpx;
	padding: 28rpx 0;
	font-size: 30rpx;
	font-weight: 600;
	box-shadow: 0 8rpx 24rpx rgba(74, 144, 226, 0.3);
	border: none;
	margin-bottom: 24rpx;
}

.password-login-btn::after {
	border: none;
}

.password-login-btn:active {
	transform: scale(0.98);
}

/* Password Form */
.password-form {
	width: 100%;
}

.input-group {
	margin-bottom: 32rpx;
}

.input-label {
	font-size: 28rpx;
	color: #333;
	font-weight: 500;
	margin-bottom: 12rpx;
	display: block;
}

.input-field {
	width: 100%;
	height: 88rpx;
	background: rgba(255, 255, 255, 0.8);
	border-radius: 16rpx;
	padding: 0 24rpx;
	font-size: 30rpx;
	color: #333;
	border: 2rpx solid rgba(0, 0, 0, 0.08);
	box-sizing: border-box;
}

.input-field:focus {
	border-color: #4a90e2;
	background: rgba(255, 255, 255, 1);
}

.login-btn {
	background: linear-gradient(135deg, #4a90e2 0%, #357abd 100%);
	color: #fff;
	border-radius: 50rpx;
	padding: 28rpx 0;
	font-size: 32rpx;
	font-weight: 600;
	box-shadow: 0 8rpx 24rpx rgba(74, 144, 226, 0.3);
	border: none;
	margin-top: 48rpx;
}

.login-btn::after {
	border: none;
}

.login-btn:active {
	transform: scale(0.98);
}

.switch-mode {
	text-align: center;
	margin-top: 32rpx;
}

/* Footer */
.footer {
	padding: 40rpx 0;
}

.agreement-text {
	font-size: 24rpx;
	color: #999;
	text-align: center;
	display: block;
}

.link {
	color: #4a90e2;
}

/* Time Gradient Background */
.time-gradient-bg {
	background: linear-gradient(135deg, #e0e7ff 0%, #d1e0ff 25%, #e8d5ff 50%, #ffd5e5 75%, #ffe8d5 100%);
}
</style>
