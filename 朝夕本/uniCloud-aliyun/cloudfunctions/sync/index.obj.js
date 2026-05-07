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
	 * 同步日记数据（双向同步）
	 * @param {Object} params 同步参数
	 * @param {Array} params.localDiaries 本地日记数组（带localUpdateTime）
	 * @param {Number} params.lastSyncTime 上次同步时间戳
	 */
	async syncDiaries(params = {}) {
		const { localDiaries = [], lastSyncTime = 0 } = params
		const now = Date.now()

		// 1. 获取云端自上次同步以来的变更
		const cloudChanges = await this._getCloudChanges(lastSyncTime)

		// 2. 处理本地上传到云端的变更
		const uploadResult = await this._uploadLocalChanges(localDiaries)

		// 3. 检测并解决冲突
		const { cloudToLocal, conflicts } = this._resolveConflicts(
			localDiaries,
			cloudChanges,
			lastSyncTime
		)

		// 4. 更新最后同步时间
		await this._updateSyncTime(now)

		return {
			code: 0,
			message: '同步成功',
			data: {
				syncTime: now,
				cloudToLocal, // 需要下载到本地的数据
				conflicts,    // 冲突列表（需要用户手动解决）
				uploaded: uploadResult.uploaded,
				updated: uploadResult.updated
			}
		}
	},

	/**
	 * 获取同步状态
	 */
	async getSyncStatus() {
		// 获取云端统计
		const cloudStats = await db.collection('diaries')
			.where({
				userId: this.userId,
				deleteTime: null
			})
			.count()

		// 获取最后同步时间
		const settingsRes = await db.collection('user_settings')
			.doc(this.userId)
			.get()

		const lastSyncTime = settingsRes.data.length > 0 
			? settingsRes.data[0].lastSyncTime 
			: null

		// 获取云端最新修改时间
		const latestRes = await db.collection('diaries')
			.where({
				userId: this.userId,
				deleteTime: null
			})
			.orderBy('updateTime', 'desc')
			.limit(1)
			.get()

		const cloudLatestTime = latestRes.data.length > 0 
			? latestRes.data[0].updateTime.getTime() 
			: 0

		return {
			code: 0,
			message: '获取成功',
			data: {
				cloudTotal: cloudStats.total,
				lastSyncTime,
				cloudLatestTime,
				needSync: lastSyncTime ? cloudLatestTime > lastSyncTime : cloudStats.total > 0
			}
		}
	},

	/**
	 * 获取云端变更（内部方法）
	 * @param {Number} lastSyncTime 上次同步时间
	 */
	async _getCloudChanges(lastSyncTime) {
		const whereCondition = {
			userId: this.userId,
			updateTime: dbCmd.gt(new Date(lastSyncTime))
		}

		const res = await db.collection('diaries')
			.where(whereCondition)
			.get()

		return res.data.map(item => ({
			_id: item._id,
			content: item.content,
			weather: item.weather,
			mood: item.mood,
			images: item.images,
			voiceUrl: item.voiceUrl,
			tags: item.tags,
			wordCount: item.wordCount,
			isPublic: item.isPublic,
			shareCode: item.shareCode,
			createTime: item.createTime.getTime(),
			updateTime: item.updateTime.getTime(),
			deleteTime: item.deleteTime ? item.deleteTime.getTime() : null
		}))
	},

	/**
	 * 上传本地变更到云端（内部方法）
	 * @param {Array} localDiaries 本地日记数组
	 */
	async _uploadLocalChanges(localDiaries) {
		let uploaded = 0
		let updated = 0

		// 确保是数组
		const diaries = Array.isArray(localDiaries) ? localDiaries : []

		for (const local of diaries) {
			if (!local._id || local._id.startsWith('local_')) {
				// 新增日记
				const newData = {
					userId: this.userId,
					content: local.content,
					weather: local.weather,
					mood: local.mood,
					images: local.images || [],
					voiceUrl: local.voiceUrl || '',
					tags: local.tags || [],
					wordCount: local.content?.length || 0,
					isPublic: local.isPublic || false,
					shareCode: local.shareCode || '',
					createTime: new Date(local.createTime || Date.now()),
					updateTime: new Date(local.updateTime || Date.now()),
					deleteTime: null
				}

				await db.collection('diaries').add(newData)
				uploaded++
			} else {
				// 更新现有日记
				const updateData = {
					content: local.content,
					weather: local.weather,
					mood: local.mood,
					images: local.images || [],
					voiceUrl: local.voiceUrl || '',
					tags: local.tags || [],
					wordCount: local.content?.length || 0,
					isPublic: local.isPublic || false,
					shareCode: local.shareCode || '',
					updateTime: new Date(local.updateTime || Date.now())
				}

				if (local.deleteTime) {
					updateData.deleteTime = new Date(local.deleteTime)
				}

				await db.collection('diaries')
					.doc(local._id)
					.where({ userId: this.userId })
					.update(updateData)
				updated++
			}
		}

		return { uploaded, updated }
	},

	/**
	 * 解决冲突（内部方法）
	 * @param {Array} localDiaries 本地日记
	 * @param {Array} cloudChanges 云端变更
	 * @param {Number} lastSyncTime 上次同步时间
	 */
	_resolveConflicts(localDiaries, cloudChanges, lastSyncTime) {
		const cloudToLocal = []
		const conflicts = []

		// 确保是数组
		const localDiariesArray = Array.isArray(localDiaries) ? localDiaries : []
		const cloudChangesArray = Array.isArray(cloudChanges) ? cloudChanges : []

		// 将本地日记转为Map，方便查找
		const localMap = new Map()
		localDiariesArray.forEach(d => {
			const id = d._id || d.localId
			if (id) localMap.set(id, d)
		})

		// 处理云端变更
		for (const cloud of cloudChangesArray) {
			const local = localMap.get(cloud._id)

			if (!local) {
				// 本地没有，需要下载
				cloudToLocal.push(cloud)
			} else if (local.localUpdateTime && cloud.updateTime > lastSyncTime) {
				// 本地和云端都有更新，检测冲突
				if (local.localUpdateTime > cloud.updateTime) {
					// 本地更新，以本地为准（已在上传时处理）
				} else if (local.localUpdateTime < cloud.updateTime) {
					// 云端更新，需要下载
					cloudToLocal.push(cloud)
				} else {
					// 时间相同，可能是同时修改，标记为冲突
					conflicts.push({
						_id: cloud._id,
						local: local,
						cloud: cloud
					})
				}
			}
		}

		return { cloudToLocal, conflicts }
	},

	/**
	 * 手动解决冲突
	 * @param {String} diaryId 日记ID
	 * @param {String} resolution 解决方案：'local' | 'cloud' | 'merge'
	 * @param {Object} mergedData 合并后的数据（resolution为'merge'时使用）
	 */
	async resolveConflict(diaryId, resolution, mergedData = null) {
		if (!diaryId) {
			throw new Error('日记ID不能为空')
		}

		if (resolution === 'cloud') {
			// 使用云端版本，不需要操作（前端直接使用云端数据）
			return {
				code: 0,
				message: '已选择云端版本'
			}
		}

		if (resolution === 'local') {
			// 使用本地版本，重新上传
			return {
				code: 0,
				message: '已选择本地版本，请重新同步'
			}
		}

		if (resolution === 'merge' && mergedData) {
			// 合并版本
			const updateData = {
				content: mergedData.content,
				weather: mergedData.weather,
				mood: mergedData.mood,
				images: mergedData.images || [],
				voiceUrl: mergedData.voiceUrl || '',
				tags: mergedData.tags || [],
				wordCount: mergedData.content?.length || 0,
				updateTime: new Date()
			}

			await db.collection('diaries')
				.doc(diaryId)
				.where({ userId: this.userId })
				.update(updateData)

			return {
				code: 0,
				message: '合并成功',
				data: {
					_id: diaryId,
					...updateData,
					updateTime: updateData.updateTime.getTime()
				}
			}
		}

		throw new Error('无效的解决方案')
	},

	/**
	 * 全量同步（首次使用或数据异常时）
	 */
	async fullSync() {
		const res = await db.collection('diaries')
			.where({
				userId: this.userId,
				deleteTime: null
			})
			.orderBy('createTime', 'desc')
			.get()

		const diaries = res.data.map(item => ({
			_id: item._id,
			content: item.content,
			weather: item.weather,
			mood: item.mood,
			images: item.images,
			voiceUrl: item.voiceUrl,
			tags: item.tags,
			wordCount: item.wordCount,
			isPublic: item.isPublic,
			shareCode: item.shareCode,
			createTime: item.createTime.getTime(),
			updateTime: item.updateTime.getTime()
		}))

		const now = Date.now()
		await this._updateSyncTime(now)

		return {
			code: 0,
			message: '全量同步成功',
			data: {
				diaries,
				syncTime: now,
				total: diaries.length
			}
		}
	},

	/**
	 * 更新最后同步时间（内部方法）
	 * @param {Number} timestamp 时间戳
	 */
	async _updateSyncTime(timestamp) {
		await db.collection('user_settings')
			.doc(this.userId)
			.update({
				lastSyncTime: timestamp,
				updateTime: new Date()
			})
	}
}
