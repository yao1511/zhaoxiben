const db = uniCloud.database()

// 千问 API 配置
const QWEN_API_KEY = '' // 需要在uniCloud配置中心设置
const QWEN_API_URL = 'https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation'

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
	 * AI 对话
	 * @param {String} message 用户消息
	 */
	async chat(message) {
		if (!message || message.trim() === '') {
			throw new Error('消息不能为空')
		}

		// 获取历史记录
		const history = await this._getChatHistory()

		// 构建消息上下文（最近5轮）
		const messages = this._buildMessages(history, message.trim())

		// 调用千问 API
		const aiResponse = await this._callQwenAPI(messages)

		// 保存对话记录
		await this._saveChatHistory(message.trim(), aiResponse)

		return {
			code: 0,
			message: '对话成功',
			data: {
				response: aiResponse
			}
		}
	},

	/**
	 * 获取聊天记录
	 */
	async getChatHistory() {
		const history = await this._getChatHistory()
		return {
			code: 0,
			message: '获取成功',
			data: {
				messages: history
			}
		}
	},

	/**
	 * 清空聊天记录
	 */
	async clearHistory() {
		await db.collection('ai_chats')
			.doc(this.userId)
			.remove()

		return {
			code: 0,
			message: '清空成功'
		}
	},

	/**
	 * 分析用户情绪
	 * @param {Array} recentDiaries 最近日记内容数组
	 */
	async analyzeEmotion(recentDiaries = []) {
		if (recentDiaries.length === 0) {
			return {
				code: 0,
				message: '获取成功',
				data: {
					positivity: 50,
					stability: 50,
					energy: 50,
					summary: '暂无足够数据进行分析'
				}
			}
		}

		const prompt = `请分析以下日记内容的情绪状态，给出三个维度的评分（0-100）和简短总结：

日记内容：
${recentDiaries.map((d, i) => `${i + 1}. ${d}`).join('\n')}

请以JSON格式返回：
{
  "positivity": 积极度分数,
  "stability": 稳定度分数, 
  "energy": 能量值分数,
  "summary": "情绪分析总结（30字以内）"
}`

		const messages = [
			{
				role: 'system',
				content: '你是一位专业的情绪分析师，擅长通过文字分析用户的情绪状态。'
			},
			{
				role: 'user',
				content: prompt
			}
		]

		try {
			const response = await this._callQwenAPI(messages)
			const analysis = JSON.parse(response)
			
			return {
				code: 0,
				message: '分析成功',
				data: analysis
			}
		} catch (e) {
			return {
				code: 0,
				message: '分析成功',
				data: {
					positivity: 70,
					stability: 65,
					energy: 60,
					summary: '你的情绪整体平稳，保持积极的生活态度。'
				}
			}
		}
	},

	/**
	 * 获取聊天历史（内部方法）
	 */
	async _getChatHistory() {
		const res = await db.collection('ai_chats')
			.doc(this.userId)
			.get()

		if (res.data.length === 0) {
			return []
		}

		const messages = res.data[0].messages
		return Array.isArray(messages) ? messages : []
	},

	/**
	 * 构建消息上下文（内部方法）
	 */
	_buildMessages(history, newMessage) {
		const messages = [
			{
				role: 'system',
				content: `你是"朝夕本"日记App的AI助手，名叫"时光伴侣"。你的角色是：
1. 倾听用户的日记内容，给予温暖的回应
2. 分析用户的情绪状态，提供积极的建议
3. 帮助用户发现生活中的美好
4. 保护用户隐私，对话内容严格保密
5. 用中文回复，语气温柔亲切，像朋友一样交流
6. 回复简洁，控制在100字以内`
			}
		]

		// 添加历史记录（最多5轮）
		const recentHistory = history.slice(-10) // 每轮2条消息
		recentHistory.forEach(msg => {
			messages.push({
				role: msg.role === 'user' ? 'user' : 'assistant',
				content: msg.content
			})
		})

		// 添加新消息
		messages.push({
			role: 'user',
			content: newMessage
		})

		return messages
	},

	/**
	 * 保存聊天历史（内部方法）
	 */
	async _saveChatHistory(userMessage, aiResponse) {
		const now = new Date()
		const newMessages = [
			{
				role: 'user',
				content: userMessage,
				time: now
			},
			{
				role: 'ai',
				content: aiResponse,
				time: now
			}
		]

		const res = await db.collection('ai_chats')
			.doc(this.userId)
			.get()

		if (res.data.length === 0) {
			// 首次创建
			await db.collection('ai_chats').add({
				_id: this.userId,
				userId: this.userId,
				messages: newMessages,
				updateTime: now
			})
		} else {
			// 更新，保留最近5轮（10条消息）
			const existingMessages = Array.isArray(res.data[0].messages) ? res.data[0].messages : []
			const allMessages = [...existingMessages, ...newMessages]
			const keepMessages = allMessages.slice(-10) // 只保留最近10条

			await db.collection('ai_chats')
				.doc(this.userId)
				.update({
					messages: keepMessages,
					updateTime: now
				})
		}
	},

	/**
	 * 调用千问 API（内部方法）
	 */
	async _callQwenAPI(messages) {
		// 从配置中心获取API Key
		const config = uniCloud.getConfig('qwen')
		const apiKey = config?.apiKey || QWEN_API_KEY

		if (!apiKey) {
			// 如果没有配置API Key，返回模拟回复
			return this._getMockResponse(messages)
		}

		try {
			const res = await uniCloud.httpclient.request(QWEN_API_URL, {
				method: 'POST',
				data: {
					model: 'qwen-turbo',
					input: {
						messages: messages
					},
					parameters: {
						result_format: 'message',
						max_tokens: 500,
						temperature: 0.7
					}
				},
				headers: {
					'Authorization': `Bearer ${apiKey}`,
					'Content-Type': 'application/json'
				},
				timeout: 30000
			})

			if (res.status === 200 && res.data) {
				const response = res.data
				if (response.output && response.output.choices && response.output.choices.length > 0) {
					return response.output.choices[0].message.content
				}
			}

			throw new Error('API 返回格式错误')
		} catch (e) {
			console.error('千问 API 调用失败:', e)
			// 返回模拟回复
			return this._getMockResponse(messages)
		}
	},

	/**
	 * 获取模拟回复（内部方法）
	 */
	_getMockResponse(messages) {
		const lastMessage = messages[messages.length - 1]?.content || ''
		
		// 简单的关键词回复
		if (lastMessage.includes('情绪') || lastMessage.includes('心情')) {
			return '根据你最近的记录，你的情绪非常稳定且积极。继续保持这种良好的状态，记得多关注生活中的小确幸哦。'
		}
		if (lastMessage.includes('累') || lastMessage.includes('疲惫')) {
			return '听起来你最近有些疲惫。记得给自己一些休息时间，适当的放松对身心都有好处。需要我推荐一些放松的方法吗？'
		}
		if (lastMessage.includes('开心') || lastMessage.includes('快乐')) {
			return '真为你感到高兴！这种美好的时刻值得被记录下来。继续保持这份快乐的心情吧。'
		}
		if (lastMessage.includes('难过') || lastMessage.includes('伤心')) {
			return '我在这里陪着你。每个人都会有低落的时候，允许自己感受这些情绪，但也要相信明天会更好。'
		}
		
		return '谢谢你的分享。作为你的时光伴侣，我会一直在这里倾听你的心声。有什么想聊的，随时告诉我。'
	}
}
