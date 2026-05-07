const db = uniCloud.database()
const dbCmd = db.command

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
				// 第二个参数可能是对象（如 getDiaryDetail(id, data)）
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
	 * 添加日记
	 * @param {Object} data 日记数据
	 */
	async addDiary(data) {
		const { content, weather, mood, images = [], voiceUrl = '', tags = [] } = data
		
		if (!content || content.trim() === '') {
			throw new Error('日记内容不能为空')
		}

		const now = new Date()
		const wordCount = content.length

		const diaryData = {
			userId: this.userId,
			content: content.trim(),
			weather,
			mood,
			images,
			voiceUrl,
			tags,
			wordCount,
			isPublic: false,
			shareCode: '',
			createTime: now,
			updateTime: now,
			deleteTime: null
		}

		const res = await db.collection('diaries').add(diaryData)

		// 更新用户统计数据
		await this.updateUserStats(wordCount)

		return {
			code: 0,
			message: '添加成功',
			data: {
				_id: res.id,
				...diaryData
			}
		}
	},

	/**
	 * 更新日记
	 * @param {String} id 日记ID
	 * @param {Object} data 更新数据
	 */
	async updateDiary(id, data) {
		const { content, weather, mood, images, voiceUrl, tags, isPublic } = data

		const updateData = {
			updateTime: new Date()
		}

		if (content !== undefined) {
			updateData.content = content.trim()
			updateData.wordCount = content.length
		}
		if (weather !== undefined) updateData.weather = weather
		if (mood !== undefined) updateData.mood = mood
		if (images !== undefined) updateData.images = images
		if (voiceUrl !== undefined) updateData.voiceUrl = voiceUrl
		if (tags !== undefined) updateData.tags = tags
		if (isPublic !== undefined) updateData.isPublic = isPublic

		const res = await db.collection('diaries')
			.where({
				_id: id,
				userId: this.userId,
				deleteTime: null
			})
			.update(updateData)

		if (res.updated === 0) {
			throw new Error('日记不存在或无权限')
		}

		return {
			code: 0,
			message: '更新成功'
		}
	},

	/**
	 * 删除日记（软删除）
	 * @param {String} id 日记ID
	 * @param {Object} data 可选参数（包含mockUserId）
	 */
	async deleteDiary(id, data = {}) {
		const res = await db.collection('diaries')
			.where({
				_id: id,
				userId: this.userId,
				deleteTime: null
			})
			.update({
				deleteTime: new Date(),
				updateTime: new Date()
			})

		if (res.updated === 0) {
			throw new Error('日记不存在或无权限')
		}

		// 重新计算统计数据
		await this.recalculateStats()

		return {
			code: 0,
			message: '删除成功'
		}
	},

	/**
	 * 获取日记列表
	 * @param {Object} params 查询参数
	 */
	async getDiaries(params = {}) {
		const { page = 1, pageSize = 20, year, month, keyword } = params

		let whereCondition = {
			userId: this.userId,
			deleteTime: null
		}

		// 按年份筛选
		if (year) {
			const startDate = new Date(`${year}-01-01`)
			const endDate = new Date(`${parseInt(year) + 1}-01-01`)
			whereCondition.createTime = dbCmd.gte(startDate).lt(endDate)
		}

		// 按月份筛选
		if (year && month) {
			const startDate = new Date(`${year}-${month}-01`)
			const nextMonth = parseInt(month) === 12 ? 1 : parseInt(month) + 1
			const nextYear = parseInt(month) === 12 ? parseInt(year) + 1 : year
			const endDate = new Date(`${nextYear}-${nextMonth}-01`)
			whereCondition.createTime = dbCmd.gte(startDate).lt(endDate)
		}

		// 关键词搜索
		if (keyword) {
			whereCondition.content = new RegExp(keyword, 'i')
		}

		const res = await db.collection('diaries')
			.where(whereCondition)
			.orderBy('createTime', 'desc')
			.skip((page - 1) * pageSize)
			.limit(pageSize)
			.get()

		// 获取总数
		const countRes = await db.collection('diaries')
			.where(whereCondition)
			.count()

		return {
			code: 0,
			message: '获取成功',
			data: {
				list: Array.isArray(res.data) ? res.data : [],
				total: countRes.total || 0,
				page,
				pageSize
			}
		}
	},

	/**
	 * 获取日记详情
	 * @param {String} id 日记ID
	 * @param {Object} data 可选参数（包含mockUserId）
	 */
	async getDiaryDetail(id, data = {}) {
		const res = await db.collection('diaries')
			.where({
				_id: id,
				userId: this.userId,
				deleteTime: null
			})
			.get()

		if (res.data.length === 0) {
			throw new Error('日记不存在')
		}

		return {
			code: 0,
			message: '获取成功',
			data: res.data[0]
		}
	},

	/**
	 * 分享日记
	 * @param {String} id 日记ID
	 * @param {Boolean} isShare 是否分享
	 */
	async shareDiary(id, isShare = true) {
		let shareCode = ''
		
		if (isShare) {
			// 生成6位分享码
			shareCode = Math.random().toString(36).substring(2, 8).toUpperCase()
		}

		const res = await db.collection('diaries')
			.where({
				_id: id,
				userId: this.userId,
				deleteTime: null
			})
			.update({
				isPublic: isShare,
				shareCode,
				updateTime: new Date()
			})

		if (res.updated === 0) {
			throw new Error('日记不存在或无权限')
		}

		return {
			code: 0,
			message: isShare ? '分享成功' : '取消分享成功',
			data: { shareCode }
		}
	},

	/**
	 * 通过分享码查看日记
	 * @param {String} shareCode 分享码
	 */
	async getDiaryByShareCode(shareCode) {
		const res = await db.collection('diaries')
			.where({
				shareCode: shareCode.toUpperCase(),
				isPublic: true,
				deleteTime: null
			})
			.get()

		if (res.data.length === 0) {
			throw new Error('分享码无效或日记不存在')
		}

		return {
			code: 0,
			message: '获取成功',
			data: res.data[0]
		}
	},

	/**
	 * 更新用户统计数据（内部方法）
	 * @param {Number} wordCount 新增字数
	 */
	async updateUserStats(wordCount) {
		const statsRes = await db.collection('user_stats')
			.doc(this.userId)
			.get()

		const today = new Date().toISOString().split('T')[0]

		if (statsRes.data.length === 0) {
			// 首次创建统计
			await db.collection('user_stats').add({
				_id: this.userId,
				userId: this.userId,
				streakDays: 1,
				totalDiaries: 1,
				totalWords: wordCount,
				lastDiaryDate: today,
				updateTime: new Date()
			})
		} else {
			const stats = statsRes.data[0]
			const lastDate = stats.lastDiaryDate
			
			// 计算连续天数
			let streakDays = stats.streakDays
			const yesterday = new Date()
			yesterday.setDate(yesterday.getDate() - 1)
			const yesterdayStr = yesterday.toISOString().split('T')[0]

			if (lastDate === today) {
				// 今天已经写过，不增加连续天数
			} else if (lastDate === yesterdayStr) {
				// 昨天写过，连续天数+1
				streakDays += 1
			} else {
				// 断开了，重新计算
				streakDays = 1
			}

			await db.collection('user_stats')
				.doc(this.userId)
				.update({
					streakDays,
					totalDiaries: stats.totalDiaries + 1,
					totalWords: stats.totalWords + wordCount,
					lastDiaryDate: today,
					updateTime: new Date()
				})
		}
	},

	/**
	 * 重新计算统计数据（内部方法）
	 */
	async recalculateStats() {
		const res = await db.collection('diaries')
			.where({
				userId: this.userId,
				deleteTime: null
			})
			.orderBy('createTime', 'asc')
			.get()

		const diaries = res.data
		const totalDiaries = diaries.length
		const totalWords = diaries.reduce((sum, d) => sum + (d.wordCount || 0), 0)

		// 计算连续天数
		let streakDays = 0
		let lastDate = null
		const today = new Date().toISOString().split('T')[0]

		for (let i = diaries.length - 1; i >= 0; i--) {
			const diaryDate = diaries[i].createTime.toISOString().split('T')[0]
			
			if (!lastDate) {
				// 最后一篇日记
				if (diaryDate === today) {
					streakDays = 1
					lastDate = diaryDate
				} else {
					break
				}
			} else {
				const lastDateObj = new Date(lastDate)
				lastDateObj.setDate(lastDateObj.getDate() - 1)
				const expectedDate = lastDateObj.toISOString().split('T')[0]
				
				if (diaryDate === expectedDate) {
					streakDays++
					lastDate = diaryDate
				} else {
					break
				}
			}
		}

		await db.collection('user_stats')
			.doc(this.userId)
			.update({
				streakDays,
				totalDiaries,
				totalWords,
				updateTime: new Date()
			})
	}
}
