const db = uniCloud.database()

module.exports = {
	_before: function() {
		const clientInfo = this.getClientInfo()
		this.userId = clientInfo.uid
		
		// 如果没有 uid，检查是否是本地模拟登录（游客模式）
		if (!this.userId) {
			// 获取调用参数
			const params = this.getParams()
			let mockUserId = null
			
			// 尝试从不同位置获取 mockUserId
			if (params && params.length > 0) {
				// 第一个参数可能是对象（包含 mockUserId）
				if (params[0] && typeof params[0] === 'object' && params[0].mockUserId) {
					mockUserId = params[0].mockUserId
				}
				// 第二个参数可能是对象
				if (!mockUserId && params[1] && typeof params[1] === 'object' && params[1].mockUserId) {
					mockUserId = params[1].mockUserId
				}
			}
			
			if (mockUserId !== undefined && mockUserId !== null && mockUserId !== '') {
				this.userId = mockUserId
			} else {
				throw new Error('未登录')
			}
		}
	},

	/**
	 * 获取用户资料
	 */
	async getProfile() {
		const res = await db.collection('user_profiles')
			.doc(this.userId)
			.get()

		if (res.data.length === 0) {
			// 首次使用，创建默认资料
			const defaultProfile = {
				_id: this.userId,
				userId: this.userId,
				nickname: '日记用户',
				avatar: '',
				bio: '',
				gender: 'secret',
				birthday: '',
				theme: 'morning',
				createTime: new Date(),
				updateTime: new Date()
			}
			await db.collection('user_profiles').add(defaultProfile)
			return {
				code: 0,
				message: '获取成功',
				data: defaultProfile
			}
		}

		return {
			code: 0,
			message: '获取成功',
			data: res.data[0]
		}
	},

	/**
	 * 更新用户资料
	 * @param {Object} data 资料数据
	 */
	async updateProfile(data) {
		const { nickname, avatar, bio, gender, birthday, theme } = data

		const updateData = {
			updateTime: new Date()
		}

		if (nickname !== undefined) updateData.nickname = nickname.trim()
		if (avatar !== undefined) updateData.avatar = avatar
		if (bio !== undefined) updateData.bio = bio.trim()
		if (gender !== undefined) updateData.gender = gender
		if (birthday !== undefined) updateData.birthday = birthday
		if (theme !== undefined) updateData.theme = theme

		const res = await db.collection('user_profiles')
			.doc(this.userId)
			.update(updateData)

		if (res.updated === 0) {
			// 可能是首次更新，先创建
			await this.getProfile()
			await db.collection('user_profiles')
				.doc(this.userId)
				.update(updateData)
		}

		return {
			code: 0,
			message: '更新成功'
		}
	},

	/**
	 * 获取用户设置
	 */
	async getSettings() {
		const res = await db.collection('user_settings')
			.doc(this.userId)
			.get()

		if (res.data.length === 0) {
			// 首次使用，创建默认设置
			const defaultSettings = {
				_id: this.userId,
				userId: this.userId,
				dailyReminder: true,
				reminderTime: '20:00',
				privacyMode: false,
				autoSyncPhoto: true,
				autoBackup: false,
				lastSyncTime: null,
				updateTime: new Date()
			}
			await db.collection('user_settings').add(defaultSettings)
			return {
				code: 0,
				message: '获取成功',
				data: defaultSettings
			}
		}

		return {
			code: 0,
			message: '获取成功',
			data: res.data[0]
		}
	},

	/**
	 * 更新用户设置
	 * @param {Object} data 设置数据
	 */
	async updateSettings(data) {
		const { 
			dailyReminder, 
			reminderTime, 
			privacyMode, 
			autoSyncPhoto, 
			autoBackup,
			lastSyncTime 
		} = data

		const updateData = {
			updateTime: new Date()
		}

		if (dailyReminder !== undefined) updateData.dailyReminder = dailyReminder
		if (reminderTime !== undefined) updateData.reminderTime = reminderTime
		if (privacyMode !== undefined) updateData.privacyMode = privacyMode
		if (autoSyncPhoto !== undefined) updateData.autoSyncPhoto = autoSyncPhoto
		if (autoBackup !== undefined) updateData.autoBackup = autoBackup
		if (lastSyncTime !== undefined) updateData.lastSyncTime = lastSyncTime

		const res = await db.collection('user_settings')
			.doc(this.userId)
			.update(updateData)

		if (res.updated === 0) {
			// 可能是首次更新，先创建
			await this.getSettings()
			await db.collection('user_settings')
				.doc(this.userId)
				.update(updateData)
		}

		return {
			code: 0,
			message: '更新成功'
		}
	},

	/**
	 * 获取用户统计数据
	 */
	async getStats() {
		const res = await db.collection('user_stats')
			.doc(this.userId)
			.get()

		if (res.data.length === 0) {
			// 没有统计数据，返回默认值
			return {
				code: 0,
				message: '获取成功',
				data: {
					streakDays: 0,
					totalDiaries: 0,
					totalWords: 0,
					lastDiaryDate: null
				}
			}
		}

		return {
			code: 0,
			message: '获取成功',
			data: res.data[0]
		}
	},

	/**
	 * 上传头像到云存储
	 * @param {String} filePath 本地文件路径
	 */
	async uploadAvatar(filePath) {
		if (!filePath) {
			throw new Error('文件路径不能为空')
		}

		// 读取文件
		const fs = require('fs')
		const buffer = fs.readFileSync(filePath)

		// 上传到云存储
		const res = await uniCloud.uploadFile({
			cloudPath: `avatars/${this.userId}/${Date.now()}.jpg`,
			fileContent: buffer
		})

		// 更新用户头像
		await this.updateProfile({ avatar: res.fileID })

		return {
			code: 0,
			message: '上传成功',
			data: {
				url: res.fileID
			}
		}
	}
}
