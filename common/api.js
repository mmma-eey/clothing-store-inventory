/**
 * 蓝染衣橱 · API 服务层
 * 对接已部署的 Flask 后端 RESTful API
 *
 * 响应格式: { code: 200, message: "ok", data: ..., meta?: {...} }
 *
 * 切换后端地址: 修改 BASE 即可
 */

// ======================== 后端地址配置 ========================
// 微信云托管：替换为你的实际域名
const BASE = 'https://flask-a8l8-284357-10-1455858868.sh.run.tcloudbase.com'

// 开发环境：本地后端
// const BASE = 'http://localhost:5000'

function url(path) {
	return BASE + path
}

// ======================== 统一请求 ========================

function request(options = {}) {
	return new Promise((resolve, reject) => {
		const config = {
			url: url(options.url || ''),
			method: options.method || 'GET',
			data: options.data || null,
			header: {
				'Content-Type': 'application/json'
			},
			timeout: 15000,
			success(res) {
				const { statusCode, data } = res
				if (statusCode >= 200 && statusCode < 300) {
					if (data && typeof data.code === 'number' && data.code >= 200 && data.code < 300) {
						resolve({ data: data.data, meta: data.meta })
					} else if (data && data.code >= 400) {
						reject({ message: data.message || '请求失败', statusCode: data.code })
					} else {
						resolve({ data, meta: null })
					}
				} else if (statusCode === 404) {
					reject({ message: '接口不存在 (404)', statusCode: 404 })
				} else {
					reject({ message: data?.message || `服务器错误 (${statusCode})`, statusCode })
				}
			},
			fail(err) {
				reject({ message: err.errMsg || '网络连接失败', statusCode: 0 })
			}
		}
		uni.request(config)
	})
}

// ======================== 库存 API ========================

export const inventoryApi = {
	/** 分页列表 */
	list(page = 1, perPage = 20) {
		return request({ url: `/api/v1/inventory/?page=${page}&per_page=${perPage}` })
	},

	/** 高级搜索 */
	search(params = {}) {
		const qs = new URLSearchParams()
		Object.keys(params).forEach(key => {
			if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
				qs.append(key, params[key])
			}
		})
		const queryStr = qs.toString()
		return request({ url: `/api/v1/inventory/search${queryStr ? '?' + queryStr : ''}` })
	},

	/** 获取单个 */
	get(id) {
		return request({ url: `/api/v1/inventory/${id}` })
	},

	/** 新增 */
	create(data) {
		return request({ method: 'POST', url: '/api/v1/inventory/', data })
	},

	/** 全量更新 */
	update(id, data) {
		return request({ method: 'PUT', url: `/api/v1/inventory/${id}`, data })
	},

	/** 部分更新 */
	patch(id, data) {
		return request({ method: 'PATCH', url: `/api/v1/inventory/${id}`, data })
	},

	/** 删除 */
	delete(id) {
		return request({ method: 'DELETE', url: `/api/v1/inventory/${id}` })
	},

	/** 分类列表 */
	categories() {
		return request({ url: '/api/v1/inventory/meta/categories' })
	},

	/** 商家列表 */
	suppliers() {
		return request({ url: '/api/v1/inventory/meta/suppliers' })
	}
}

// ======================== 销售 API ========================

export const salesApi = {
	list(page = 1, perPage = 20) {
		return request({ url: `/api/v1/sales/?page=${page}&per_page=${perPage}` })
	},

	search(params = {}) {
		const qs = new URLSearchParams()
		Object.keys(params).forEach(key => {
			if (params[key] !== null && params[key] !== undefined && params[key] !== '') {
				qs.append(key, params[key])
			}
		})
		const queryStr = qs.toString()
		return request({ url: `/api/v1/sales/search${queryStr ? '?' + queryStr : ''}` })
	},

	get(id) {
		return request({ url: `/api/v1/sales/${id}` })
	},

	create(data) {
		return request({ method: 'POST', url: '/api/v1/sales/', data })
	},

	update(id, data) {
		return request({ method: 'PUT', url: `/api/v1/sales/${id}`, data })
	},

	delete(id) {
		return request({ method: 'DELETE', url: `/api/v1/sales/${id}` })
	}
}

// ======================== 文件上传 API ========================

export const uploadApi = {
	/**
	 * 上传图片到 COS（小程序端用 uni.uploadFile）
	 * 返回 Promise<{ url, filename }>
	 */
	uploadImage(filePath) {
		return new Promise((resolve, reject) => {
			uni.uploadFile({
				url: url('/api/v1/upload/image'),
				filePath,
				name: 'file',
				header: {
					'Content-Type': 'multipart/form-data'
				},
				success(res) {
					try {
						const data = JSON.parse(res.data)
						if (data.code >= 200 && data.code < 300) {
							resolve(data.data)
						} else {
							reject({ message: data.message || '上传失败', statusCode: data.code })
						}
					} catch (e) {
						reject({ message: '响应解析失败', statusCode: res.statusCode })
					}
				},
				fail(err) {
					reject({ message: err.errMsg || '网络错误', statusCode: 0 })
				}
			})
		})
	}
}

// ======================== 健康检查 ========================

export function checkHealth() {
	return request({ url: '/api/health' })
}
