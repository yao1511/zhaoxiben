// API 基础配置
// const BASE_URL = 'http://localhost:8080' // 开发环境
const BASE_URL = 'http://47.113.230.30:8080' // 生产环境

// 获取完整的图片 URL
export const getFullImageUrl = (url) => {
	if (!url) return ''
	if (url.startsWith('http')) return url
	return BASE_URL + url
}

// 请求封装
const request = (options) => {
	return new Promise((resolve, reject) => {
		// 获取 token
		const token = uni.getStorageSync('token')
		
		uni.request({
			url: BASE_URL + options.url,
			method: options.method || 'GET',
			data: options.data || {},
			header: {
				'Content-Type': 'application/json',
				'Authorization': token ? `Bearer ${token}` : '',
				...options.header
			},
			success: (res) => {
				if (res.statusCode === 200) {
					if (res.data.code === 0) {
						resolve(res.data)
					} else {
						uni.showToast({
							title: res.data.message || '请求失败',
							icon: 'none'
						})
						reject(res.data)
					}
				} else if (res.statusCode === 401) {
					// Token 过期，清除登录状态并跳转登录页
					uni.removeStorageSync('token')
					uni.removeStorageSync('userId')
					uni.removeStorageSync('userInfo')
					uni.showToast({
						title: '登录已过期，请重新登录',
						icon: 'none'
					})
					setTimeout(() => {
						uni.reLaunch({
							url: '/pages/login/login'
						})
					}, 1500)
					reject(new Error('Unauthorized'))
				} else {
					uni.showToast({
						title: '网络错误',
						icon: 'none'
					})
					reject(new Error('Network Error'))
				}
			},
			fail: (err) => {
				uni.showToast({
					title: '网络请求失败',
					icon: 'none'
				})
				reject(err)
			}
		})
	})
}

// API 接口集合
const api = {
	// ========== 认证模块 ==========
	// 游客登录
	guestLogin() {
		return request({
			url: '/api/auth/guest',
			method: 'POST'
		})
	},
	
	// 微信登录
	wechatLogin(code) {
		return request({
			url: '/api/auth/wechat',
			method: 'POST',
			data: { code }
		})
	},
	
	// 账号密码登录
	passwordLogin(username, password) {
		return request({
			url: '/api/auth/login',
			method: 'POST',
			data: { username, password }
		})
	},
	
	// 用户注册
	register(username, password, nickname) {
		return request({
			url: '/api/auth/register',
			method: 'POST',
			data: { username, password, nickname }
		})
	},
	
	// ========== 用户模块 ==========
	// 获取用户信息
	getUserInfo() {
		return request({
			url: '/api/user/info',
			method: 'GET'
		})
	},
	
	// 更新用户信息
	updateUserInfo(data) {
		return request({
			url: '/api/user/info',
			method: 'PUT',
			data
		})
	},

	// 获取用户统计数据
	getUserStats() {
		return request({
			url: '/api/user/stats',
			method: 'GET'
		})
	},

	// ========== 日记模块 ==========
	// 创建日记
	createDiary(data) {
		return request({
			url: '/api/diary',
			method: 'POST',
			data
		})
	},
	
	// 获取日记列表
	getDiaryList(page = 1, size = 20) {
		return request({
			url: `/api/diary?page=${page}&size=${size}`,
			method: 'GET'
		})
	},
	
	// 获取日记详情
	getDiaryDetail(id) {
		console.log('API 获取日记详情 - id:', id, '类型:', typeof id)
		return request({
			url: `/api/diary/${id}`,
			method: 'GET'
		})
	},
	
	// 更新日记
	updateDiary(id, data) {
		return request({
			url: `/api/diary/${id}`,
			method: 'PUT',
			data
		})
	},
	
	// 删除日记
	deleteDiary(id) {
		return request({
			url: `/api/diary/${id}`,
			method: 'DELETE'
		})
	},
	
	// 搜索日记
	searchDiaries(params) {
		const query = Object.keys(params)
			.filter(key => params[key] !== undefined && params[key] !== null && params[key] !== '')
			.map(key => `${key}=${encodeURIComponent(params[key])}`)
			.join('&')
		return request({
			url: `/api/diary/search?${query}`,
			method: 'GET'
		})
	},
	
	// 按日期获取日记
	getDiariesByDate(date) {
		return request({
			url: `/api/diary/by-date?date=${date}`,
			method: 'GET'
		})
	},
	
	// ========== AI 模块 ==========
	// AI 对话
	chat(message) {
		return request({
			url: '/api/chat',
			method: 'POST',
			data: { message }
		})
	},

	// 获取聊天历史
	getChatHistory(page = 1, pageSize = 20) {
		return request({
			url: `/api/chat/history?page=${page}&pageSize=${pageSize}`,
			method: 'GET'
		})
	},

	// 清空聊天历史
	clearChatHistory() {
		return request({
			url: '/api/chat/history',
			method: 'DELETE'
		})
	},

	// 情感分析
	analyzeSentiment(content) {
		return request({
			url: '/api/chat/analyze',
			method: 'POST',
			data: { content }
		})
	},

	// ========== RAG 模块 ==========
	// RAG 对话（基于日记的智能对话）
	ragChat(message) {
		return request({
			url: '/api/chat/rag',
			method: 'POST',
			data: { message }
		})
	},

	// ========== 情绪周报模块 ==========
	// 获取情绪周报
	getMoodWeekly() {
		return request({
			url: '/api/mood/weekly',
			method: 'GET'
		})
	}
}

export default api
