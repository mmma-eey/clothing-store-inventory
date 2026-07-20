/**
 * 蓝染衣橱 · 数据层 (API-first)
 * 内部通过 API 层与后端交互，本地状态作为缓存
 * 保持与旧版相同的函数签名，确保视图组件无痛兼容
 */

import { inventoryApi, salesApi } from '@/common/api.js'

const STORAGE_KEY = 'atelier_indigo_store_v1'
export const LOW_STOCK_THRESHOLD = 8

export const CATEGORIES = ['裙子', '裤子', '上衣', '外套', '内衣', '帽子', '饰品', '鞋', '包', '套装', '其他']
export const SIZES = ['均码', 'XS', 'S', 'M', 'L', 'XL', 'XXL']

/* 面料色票：名称 + 色值 */
export const FABRIC_COLORS = [
	{ name: '本白', hex: '#F2EEE6' },
	{ name: '燕麦', hex: '#D8CBB2' },
	{ name: '驼色', hex: '#B08D57' },
	{ name: '咖啡', hex: '#6B4F3A' },
	{ name: '炭黑', hex: '#2B2B2E' },
	{ name: '藏青', hex: '#22304A' },
	{ name: '牛仔蓝', hex: '#4A6FA5' },
	{ name: '雾蓝', hex: '#9BB4C8' },
	{ name: '豆沙粉', hex: '#D9A5A0' },
	{ name: '砖红', hex: '#B5502F' },
	{ name: '芥末黄', hex: '#D3A93C' },
	{ name: '墨绿', hex: '#3E5C4B' }
]

/* 默认支付方式 */
const DEFAULT_PAY_METHODS = [
	{ id: 'pm_wechat', name: '微信支付', color: '#07C160' },
	{ id: 'pm_alipay', name: '支付宝', color: '#1677FF' },
	{ id: 'pm_cash', name: '现金', color: '#8A6D3B' },
	{ id: 'pm_card', name: '银行卡', color: '#5A4FCF' }
]

const PAY_PALETTE = ['#C2452D', '#3E7C59', '#D3A93C', '#2E4A7A', '#8A6D3B', '#B5502F', '#4A6FA5', '#3E5C4B']

/* ---------------- 工具函数 ---------------- */

function pad(n) {
	return n < 10 ? '0' + n : '' + n
}

export function formatDate(d) {
	const date = d instanceof Date ? d : new Date(d)
	return `${date.getFullYear()}-${pad(date.getMonth() + 1)}-${pad(date.getDate())}`
}

export function today() {
	return formatDate(new Date())
}

function daysAgo(n) {
	const d = new Date()
	d.setDate(d.getDate() - n)
	return formatDate(d)
}

let uid = 1000
function genId(prefix) {
	uid += 1
	return prefix + '_' + Date.now().toString(36) + uid.toString(36)
}

/* ---------------- 种子数据 ---------------- */

function seedData() {
	const products = [
		{ id: 'p1', name: '廓形白衬衫', category: '上装', sub_category: '', size: 'M', color: '本白', colorHex: '#F2EEE6', total_quantity: 32, qty: 32, purchase_price: 89, price: 89, supplier: '杭州织造厂', order_number: 'IV-001', image_url: '', size_quantity: { 'M': 32 }, stock_in_time: '2026-06-30', createdAt: Date.now() - 86400000 * 20, created_at: new Date(Date.now() - 86400000 * 20).toISOString() },
		{ id: 'p2', name: '高腰直筒牛仔裤', category: '下装', sub_category: '', size: 'L', color: '牛仔蓝', colorHex: '#4A6FA5', total_quantity: 18, qty: 18, purchase_price: 129, price: 129, supplier: '广州牛仔厂', order_number: 'IV-002', image_url: '', size_quantity: { 'L': 18 }, stock_in_time: '2026-07-02', createdAt: Date.now() - 86400000 * 18, created_at: new Date(Date.now() - 86400000 * 18).toISOString() },
		{ id: 'p3', name: '亚麻茶歇裙', category: '裙装', sub_category: '', size: 'S', color: '燕麦', colorHex: '#D8CBB2', total_quantity: 6, qty: 6, purchase_price: 159, price: 159, supplier: '苏州亚麻坊', order_number: 'IV-003', image_url: '', size_quantity: { 'S': 6 }, stock_in_time: '2026-07-05', createdAt: Date.now() - 86400000 * 15, created_at: new Date(Date.now() - 86400000 * 15).toISOString() },
		{ id: 'p4', name: '羊毛呢大衣', category: '外套', sub_category: '', size: 'M', color: '驼色', colorHex: '#B08D57', total_quantity: 4, qty: 4, purchase_price: 399, price: 399, supplier: '鄂尔多斯羊毛厂', order_number: 'IV-004', image_url: '', size_quantity: { 'M': 4 }, stock_in_time: '2026-07-08', createdAt: Date.now() - 86400000 * 12, created_at: new Date(Date.now() - 86400000 * 12).toISOString() },
		{ id: 'p5', name: '重磅棉T恤', category: '上装', sub_category: '', size: 'XL', color: '炭黑', colorHex: '#2B2B2E', total_quantity: 45, qty: 45, purchase_price: 59, price: 59, supplier: '杭州织造厂', order_number: 'IV-005', image_url: '', size_quantity: { 'XL': 45 }, stock_in_time: '2026-07-10', createdAt: Date.now() - 86400000 * 10, created_at: new Date(Date.now() - 86400000 * 10).toISOString() },
		{ id: 'p6', name: '针织开衫', category: '上装', sub_category: '', size: 'M', color: '豆沙粉', colorHex: '#D9A5A0', total_quantity: 12, qty: 12, purchase_price: 139, price: 139, supplier: '杭州织造厂', order_number: 'IV-006', image_url: '', size_quantity: { 'M': 12 }, stock_in_time: '2026-07-12', createdAt: Date.now() - 86400000 * 8, created_at: new Date(Date.now() - 86400000 * 8).toISOString() },
		{ id: 'p7', name: '垂感阔腿裤', category: '下装', sub_category: '', size: 'M', color: '藏青', colorHex: '#22304A', total_quantity: 22, qty: 22, purchase_price: 119, price: 119, supplier: '广州牛仔厂', order_number: 'IV-007', image_url: '', size_quantity: { 'M': 22 }, stock_in_time: '2026-07-14', createdAt: Date.now() - 86400000 * 6, created_at: new Date(Date.now() - 86400000 * 6).toISOString() },
		{ id: 'p8', name: '帆布托特包', category: '鞋包', sub_category: '', size: '均码', color: '芥末黄', colorHex: '#D3A93C', total_quantity: 5, qty: 5, purchase_price: 79, price: 79, supplier: '广州皮具厂', order_number: 'IV-008', image_url: '', size_quantity: { '均码': 5 }, stock_in_time: '2026-07-16', createdAt: Date.now() - 86400000 * 4, created_at: new Date(Date.now() - 86400000 * 4).toISOString() },
		{ id: 'p9', name: '真丝方巾', category: '配饰', sub_category: '', size: '均码', color: '砖红', colorHex: '#B5502F', total_quantity: 26, qty: 26, purchase_price: 49, price: 49, supplier: '苏州丝绸厂', order_number: 'IV-009', image_url: '', size_quantity: { '均码': 26 }, stock_in_time: '2026-07-18', createdAt: Date.now() - 86400000 * 2, created_at: new Date(Date.now() - 86400000 * 2).toISOString() }
	]
	const records = [
		{ id: 'r1', type: 'income', amount: 267, date: daysAgo(0), productId: 'p1', productName: '廓形白衬衫', payMethod: '微信支付', note: '售出 3 件', stockDeducted: 0, sale_date: daysAgo(0), product_id: 'p1', product_name: '廓形白衬衫', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 3600000).toISOString(), createdAt: Date.now() - 3600000 },
		{ id: 'r2', type: 'income', amount: 399, date: daysAgo(0), productId: 'p4', productName: '羊毛呢大衣', payMethod: '支付宝', note: '', stockDeducted: 0, sale_date: daysAgo(0), product_id: 'p4', product_name: '羊毛呢大衣', payment_method: '支付宝', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 7200000).toISOString(), createdAt: Date.now() - 7200000 },
		{ id: 'r3', type: 'expense', amount: 1200, date: daysAgo(1), productId: '', productName: '', payMethod: '银行卡', note: '秋冬面料采购定金', stockDeducted: 0, sale_date: daysAgo(1), product_id: '', product_name: '', payment_method: '银行卡', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 86400000).toISOString(), createdAt: Date.now() - 86400000 },
		{ id: 'r4', type: 'income', amount: 118, date: daysAgo(1), productId: 'p5', productName: '重磅棉T恤', payMethod: '微信支付', note: '售出 2 件', stockDeducted: 0, sale_date: daysAgo(1), product_id: 'p5', product_name: '重磅棉T恤', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 90000000).toISOString(), createdAt: Date.now() - 90000000 },
		{ id: 'r5', type: 'income', amount: 159, date: daysAgo(2), productId: 'p3', productName: '亚麻茶歇裙', payMethod: '现金', note: '', stockDeducted: 0, sale_date: daysAgo(2), product_id: 'p3', product_name: '亚麻茶歇裙', payment_method: '现金', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 172800000).toISOString(), createdAt: Date.now() - 172800000 },
		{ id: 'r6', type: 'expense', amount: 260, date: daysAgo(2), productId: '', productName: '', payMethod: '支付宝', note: '店铺绿植与陈列道具', stockDeducted: 0, sale_date: daysAgo(2), product_id: '', product_name: '', payment_method: '支付宝', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 176000000).toISOString(), createdAt: Date.now() - 176000000 },
		{ id: 'r7', type: 'income', amount: 238, date: daysAgo(3), productId: 'p7', productName: '垂感阔腿裤', payMethod: '微信支付', note: '售出 2 件', stockDeducted: 0, sale_date: daysAgo(3), product_id: 'p7', product_name: '垂感阔腿裤', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 259200000).toISOString(), createdAt: Date.now() - 259200000 },
		{ id: 'r8', type: 'income', amount: 49, date: daysAgo(4), productId: 'p9', productName: '真丝方巾', payMethod: '现金', note: '', stockDeducted: 0, sale_date: daysAgo(4), product_id: 'p9', product_name: '真丝方巾', payment_method: '现金', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 345600000).toISOString(), createdAt: Date.now() - 345600000 },
		{ id: 'r9', type: 'expense', amount: 88, date: daysAgo(5), productId: '', productName: '', payMethod: '微信支付', note: '快递费', stockDeducted: 0, sale_date: daysAgo(5), product_id: '', product_name: '', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 432000000).toISOString(), createdAt: Date.now() - 432000000 },
		{ id: 'r10', type: 'income', amount: 278, date: daysAgo(5), productId: 'p6', productName: '针织开衫', payMethod: '支付宝', note: '售出 2 件', stockDeducted: 0, sale_date: daysAgo(5), product_id: 'p6', product_name: '针织开衫', payment_method: '支付宝', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 435000000).toISOString(), createdAt: Date.now() - 435000000 },
		{ id: 'r11', type: 'income', amount: 129, date: daysAgo(6), productId: 'p2', productName: '高腰直筒牛仔裤', payMethod: '微信支付', note: '', stockDeducted: 0, sale_date: daysAgo(6), product_id: 'p2', product_name: '高腰直筒牛仔裤', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 518400000).toISOString(), createdAt: Date.now() - 518400000 },
		{ id: 'r12', type: 'expense', amount: 3500, date: daysAgo(8), productId: '', productName: '', payMethod: '银行卡', note: '店铺月租', stockDeducted: 0, sale_date: daysAgo(8), product_id: '', product_name: '', payment_method: '银行卡', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 691200000).toISOString(), createdAt: Date.now() - 691200000 },
		{ id: 'r13', type: 'income', amount: 516, date: daysAgo(10), productId: 'p2', productName: '高腰直筒牛仔裤', payMethod: '微信支付', note: '售出 4 件', stockDeducted: 0, sale_date: daysAgo(10), product_id: 'p2', product_name: '高腰直筒牛仔裤', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 864000000).toISOString(), createdAt: Date.now() - 864000000 },
		{ id: 'r14', type: 'income', amount: 89, date: daysAgo(12), productId: 'p1', productName: '廓形白衬衫', payMethod: '现金', note: '', stockDeducted: 0, sale_date: daysAgo(12), product_id: 'p1', product_name: '廓形白衬衫', payment_method: '现金', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 1036800000).toISOString(), createdAt: Date.now() - 1036800000 },
		{ id: 'r15', type: 'expense', amount: 420, date: daysAgo(13), productId: '', productName: '', payMethod: '支付宝', note: '衣架与包装耗材', stockDeducted: 0, sale_date: daysAgo(13), product_id: '', product_name: '', payment_method: '支付宝', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 1123200000).toISOString(), createdAt: Date.now() - 1123200000 },
		{ id: 'r16', type: 'income', amount: 638, date: daysAgo(15), productId: 'p4', productName: '羊毛呢大衣', payMethod: '银行卡', note: '售出 2 件', stockDeducted: 0, sale_date: daysAgo(15), product_id: 'p4', product_name: '羊毛呢大衣', payment_method: '银行卡', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 1296000000).toISOString(), createdAt: Date.now() - 1296000000 },
		{ id: 'r17', type: 'income', amount: 177, date: daysAgo(18), productId: 'p5', productName: '重磅棉T恤', payMethod: '微信支付', note: '售出 3 件', stockDeducted: 0, sale_date: daysAgo(18), product_id: 'p5', product_name: '重磅棉T恤', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 1555200000).toISOString(), createdAt: Date.now() - 1555200000 },
		{ id: 'r18', type: 'expense', amount: 199, date: daysAgo(21), productId: '', productName: '', payMethod: '微信支付', note: '会员系统月费', stockDeducted: 0, sale_date: daysAgo(21), product_id: '', product_name: '', payment_method: '微信支付', discount: 0, profit: 0, order_number: '', created_at: new Date(Date.now() - 1814400000).toISOString(), createdAt: Date.now() - 1814400000 }
	]
	return {
		products,
		records,
		payMethods: DEFAULT_PAY_METHODS.slice(),
		seeded: true
	}
}

/* ---------------- 状态 ---------------- */

const state = {
	products: [],
	records: [],
	payMethods: []
}

/* ---------------- API → 本地字段转换 ---------------- */

/**
 * 将后端 Inventory model 转换为本地存储格式
 * 同时保留 old-style 别名 (qty, price, createdAt, color, colorHex)
 */
function transformProduct(apiP) {
	const p = {
		id: apiP.id,
		name: apiP.name || '',
		image_url: apiP.image_url || '',
		order_number: apiP.order_number || '',
		category: apiP.category || '',
		sub_category: apiP.sub_category || '',
		purchase_price: apiP.purchase_price != null ? Number(apiP.purchase_price) : 0,
		supplier: apiP.supplier || '',
		size: apiP.size || '',
		size_quantity: apiP.size_quantity || {},
		total_quantity: apiP.total_quantity != null ? Number(apiP.total_quantity) : 0,
		stock_in_time: apiP.stock_in_time || '',
		created_at: apiP.created_at || '',
		updated_at: apiP.updated_at || '',
		// old-style aliases
		qty: apiP.total_quantity != null ? Number(apiP.total_quantity) : 0,
		price: apiP.purchase_price != null ? Number(apiP.purchase_price) : 0,
		createdAt: apiP.created_at ? new Date(apiP.created_at).getTime() : Date.now(),
		color: '',
		colorHex: ''
	}
	return p
}

/**
 * 将后端 SalesRecord 转换为本地存储格式
 * 后端只有销售记录，统一映射为 income 类型
 */
function transformRecord(apiR) {
	return {
		id: apiR.id,
		type: 'income',
		amount: apiR.amount != null ? Number(apiR.amount) : 0,
		date: apiR.sale_date || '',
		productId: apiR.product_id || '',
		productName: apiR.product_name || '',
		payMethod: apiR.payment_method || '',
		note: apiR.note || '',
		stockDeducted: 0,
		// backend fields
		sale_date: apiR.sale_date || '',
		product_id: apiR.product_id || '',
		product_name: apiR.product_name || '',
		payment_method: apiR.payment_method || '',
		discount: apiR.discount != null ? Number(apiR.discount) : 0,
		profit: apiR.profit != null ? Number(apiR.profit) : 0,
		order_number: apiR.order_number || '',
		created_at: apiR.created_at || '',
		createdAt: apiR.created_at ? new Date(apiR.created_at).getTime() : Date.now()
	}
}

/* ---------------- 本地缓存读写 ---------------- */

function readCache() {
	try {
		const raw = uni.getStorageSync(STORAGE_KEY)
		if (raw && raw.seeded) {
			return raw
		}
	} catch (e) {
		// ignore
	}
	return null
}

function writeCache(data) {
	try {
		uni.setStorageSync(STORAGE_KEY, {
			products: data.products || state.products,
			records: data.records || state.records,
			payMethods: data.payMethods || state.payMethods,
			seeded: true
		})
	} catch (e) {
		// ignore
	}
}

/* ---------------- 核心函数 ---------------- */

/**
 * 加载数据：优先使用本地缓存，同时异步从 API 拉取最新数据
 */
export function loadStore() {
	const cached = readCache()
	if (cached) {
		state.products = cached.products || []
		state.records = cached.records || []
		state.payMethods = (cached.payMethods && cached.payMethods.length) ? cached.payMethods : DEFAULT_PAY_METHODS.slice()
	} else {
		const seed = seedData()
		state.products = seed.products
		state.records = seed.records
		state.payMethods = seed.payMethods
		writeCache({ products: state.products, records: state.records, payMethods: state.payMethods })
	}

	// 异步从 API 拉取最新数据
	fetchProducts().then(() => {
		writeCache({ products: state.products, records: state.records, payMethods: state.payMethods })
	}).catch(() => {})

	fetchRecords().then(() => {
		writeCache({ products: state.products, records: state.records, payMethods: state.payMethods })
	}).catch(() => {})

	return state
}

async function fetchProducts(page = 1, accumulated = []) {
	try {
		const res = await inventoryApi.list(page, 100)
		if (res && res.data) {
			const items = Array.isArray(res.data) ? res.data : []
			const transformed = items.map(transformProduct)
			const all = accumulated.concat(transformed)
			const meta = res.meta || {}
			if (meta.total_pages && page < meta.total_pages) {
				return fetchProducts(page + 1, all)
			}
			// 合并：保留本地已有的 id（可能包含本地新增/编辑的数据），API 数据覆盖同 id
			const existingIds = new Set(all.map(p => String(p.id)))
			const filtered = state.products.filter(p => !existingIds.has(String(p.id)))
			state.products = [...all, ...filtered]
			return all
		}
	} catch (e) {
		// 静默失败，使用本地缓存
	}
	return accumulated
}

async function fetchRecords(page = 1, accumulated = []) {
	try {
		const res = await salesApi.list(page, 100)
		if (res && res.data) {
			const items = Array.isArray(res.data) ? res.data : []
			const transformed = items.map(transformRecord)
			const all = accumulated.concat(transformed)
			const meta = res.meta || {}
			if (meta.total_pages && page < meta.total_pages) {
				return fetchRecords(page + 1, all)
			}
			// 合并：保留本地 expense 记录（API 中没有），API 数据覆盖同 id
			const existingIds = new Set(all.map(r => String(r.id)))
			const filtered = state.records.filter(r => !existingIds.has(String(r.id)))
			state.records = [...all, ...filtered]
			return all
		}
	} catch (e) {
		// 静默失败
	}
	return accumulated
}

export function saveStore() {
	writeCache({ products: state.products, records: state.records, payMethods: state.payMethods })
}

export function getState() {
	return state
}

/* ---------------- 库存 CRUD ---------------- */

export function addProduct(data) {
	const product = {
		id: genId('p'),
		name: data.name || '',
		image_url: data.image_url || '',
		order_number: data.order_number || '',
		category: data.category || '',
		sub_category: data.sub_category || '',
		purchase_price: Number(data.purchase_price) || 0,
		supplier: data.supplier || '',
		size: data.size || '',
		size_quantity: data.size_quantity || {},
		total_quantity: calcTotalQty(data.size_quantity),
		stock_in_time: formatDate(new Date()),
		created_at: new Date().toISOString(),
		updated_at: new Date().toISOString(),
		// old-style aliases
		qty: calcTotalQty(data.size_quantity),
		price: Number(data.purchase_price) || 0,
		color: '',
		colorHex: '',
		createdAt: Date.now()
	}
	state.products.unshift(product)
	saveStore()

	// 异步 API 创建
	inventoryApi.create({
		name: data.name,
		image_url: data.image_url || '',
		order_number: data.order_number || '',
		category: data.category || '',
		sub_category: data.sub_category || '',
		purchase_price: Number(data.purchase_price) || 0,
		supplier: data.supplier || '',
		size: data.size || '',
		size_quantity: data.size_quantity || {}
	}).then(res => {
		if (res && res.data) {
			const apiProduct = transformProduct(res.data)
			const idx = state.products.findIndex(p => p.id === product.id)
			if (idx > -1) {
				state.products.splice(idx, 1, apiProduct)
			} else {
				// 依然替换临时 id
				const tempIdx = state.products.findIndex(p => p.name === apiProduct.name && p.purchase_price === apiProduct.purchase_price)
				if (tempIdx > -1) {
					state.products.splice(tempIdx, 1, apiProduct)
				} else {
					state.products.unshift(apiProduct)
				}
			}
			saveStore()
		}
	}).catch(() => {})

	return product
}

function calcTotalQty(sizeQuantity) {
	if (!sizeQuantity || typeof sizeQuantity !== 'object') return 0
	return Object.values(sizeQuantity).reduce((sum, v) => sum + (Number(v) || 0), 0)
}

export function updateProduct(id, data) {
	const p = state.products.find(item => String(item.id) === String(id))
	if (!p) return null

	const totalQty = data.size_quantity ? calcTotalQty(data.size_quantity) : (data.total_quantity != null ? Number(data.total_quantity) : p.total_quantity)

	Object.assign(p, {
		name: data.name != null ? data.name : p.name,
		image_url: data.image_url != null ? data.image_url : p.image_url,
		order_number: data.order_number != null ? data.order_number : p.order_number,
		category: data.category != null ? data.category : p.category,
		sub_category: data.sub_category != null ? data.sub_category : p.sub_category,
		purchase_price: data.purchase_price != null ? Number(data.purchase_price) : p.purchase_price,
		supplier: data.supplier != null ? data.supplier : p.supplier,
		size: data.size != null ? data.size : p.size,
		size_quantity: data.size_quantity != null ? data.size_quantity : p.size_quantity,
		total_quantity: totalQty,
		updated_at: new Date().toISOString(),
		// old-style aliases
		qty: totalQty,
		price: data.purchase_price != null ? Number(data.purchase_price) : p.purchase_price
	})
	saveStore()

	// 异步 API 更新
	inventoryApi.update(id, {
		name: p.name,
		image_url: p.image_url,
		order_number: p.order_number,
		category: p.category,
		sub_category: p.sub_category,
		purchase_price: p.purchase_price,
		supplier: p.supplier,
		size: p.size,
		size_quantity: p.size_quantity
	}).catch(() => {})

	return p
}

export function deleteProduct(id) {
	const idx = state.products.findIndex(item => String(item.id) === String(id))
	if (idx > -1) {
		state.products.splice(idx, 1)
		saveStore()
	}

	// 异步 API 删除
	inventoryApi.delete(id).catch(() => {})
}

export function getProduct(id) {
	return state.products.find(item => String(item.id) === String(id))
}

export function lowStockProducts() {
	return state.products.filter(p => p.total_quantity <= LOW_STOCK_THRESHOLD)
}

export function stockSummary() {
	const totalQty = state.products.reduce((sum, p) => sum + (p.total_quantity || 0), 0)
	const totalValue = state.products.reduce((sum, p) => sum + (p.total_quantity || 0) * (p.purchase_price || 0), 0)
	return { totalQty, totalValue, kinds: state.products.length }
}

/* ---------------- 记账 CRUD ---------------- */

export function addRecord(data) {
	const record = {
		id: genId('r'),
		type: data.type || 'income',
		amount: Number(data.amount) || 0,
		date: data.date || data.sale_date || '',
		productId: data.productId || data.product_id || '',
		productName: data.productName || data.product_name || '',
		payMethod: data.payMethod || data.payment_method || '',
		note: data.note || '',
		stockDeducted: 0,
		// backend fields
		sale_date: data.sale_date || data.date || '',
		product_id: data.product_id || data.productId || '',
		product_name: data.product_name || data.productName || '',
		payment_method: data.payment_method || data.payMethod || '',
		discount: Number(data.discount) || 0,
		profit: Number(data.profit) || 0,
		order_number: data.order_number || '',
		created_at: new Date().toISOString(),
		createdAt: Date.now()
	}

	if (record.type === 'income' && record.productId) {
		const p = getProduct(record.productId)
		if (p && p.total_quantity > 0) {
			p.total_quantity -= 1
			p.qty = p.total_quantity
			record.stockDeducted = 1
		}
	}
	state.records.unshift(record)
	saveStore()

	// 异步 API 创建
	salesApi.create({
		sale_date: record.sale_date,
		product_id: record.product_id,
		amount: record.amount,
		discount: record.discount,
		profit: record.profit,
		payment_method: record.payment_method,
		order_number: record.order_number,
		note: record.note
	}).then(res => {
		if (res && res.data) {
			const apiRecord = transformRecord(res.data)
			const idx = state.records.findIndex(r => r.id === record.id)
			if (idx > -1) {
				state.records.splice(idx, 1, apiRecord)
			} else {
				const tempIdx = state.records.findIndex(r => r.sale_date === apiRecord.sale_date && r.amount === apiRecord.amount)
				if (tempIdx > -1) {
					state.records.splice(tempIdx, 1, apiRecord)
				} else {
					state.records.unshift(apiRecord)
				}
			}
			saveStore()
		}
	}).catch(() => {})

	return record
}

export function updateRecord(id, data) {
	const r = state.records.find(item => String(item.id) === String(id))
	if (!r) return null

	// 回补旧的库存扣减
	if (r.stockDeducted && r.productId) {
		const oldP = getProduct(r.productId)
		if (oldP) {
			oldP.total_quantity += r.stockDeducted
			oldP.qty = oldP.total_quantity
		}
		r.stockDeducted = 0
	}

	Object.assign(r, {
		type: data.type != null ? data.type : r.type,
		amount: data.amount != null ? Number(data.amount) : r.amount,
		date: data.date != null ? data.date : (data.sale_date != null ? data.sale_date : r.date),
		productId: data.productId != null ? data.productId : (data.product_id != null ? data.product_id : r.productId),
		productName: data.productName != null ? data.productName : (data.product_name != null ? data.product_name : r.productName),
		payMethod: data.payMethod != null ? data.payMethod : (data.payment_method != null ? data.payment_method : r.payMethod),
		note: data.note != null ? data.note : r.note,
		sale_date: data.sale_date != null ? data.sale_date : (data.date != null ? data.date : r.sale_date),
		product_id: data.product_id != null ? data.product_id : (data.productId != null ? data.productId : r.product_id),
		product_name: data.product_name != null ? data.product_name : (data.productName != null ? data.productName : r.product_name),
		payment_method: data.payment_method != null ? data.payment_method : (data.payMethod != null ? data.payMethod : r.payment_method),
		discount: data.discount != null ? Number(data.discount) : (r.discount || 0),
		profit: data.profit != null ? Number(data.profit) : (r.profit || 0),
		order_number: data.order_number != null ? data.order_number : (r.order_number || '')
	})

	// 应用新的库存扣减
	if (r.type === 'income' && r.productId) {
		const p = getProduct(r.productId)
		if (p && p.total_quantity > 0) {
			p.total_quantity -= 1
			p.qty = p.total_quantity
			r.stockDeducted = 1
		}
	}
	saveStore()

	// 异步 API 更新
	salesApi.update(id, {
		sale_date: r.sale_date,
		product_id: r.product_id,
		amount: r.amount,
		discount: r.discount,
		profit: r.profit,
		payment_method: r.payment_method,
		order_number: r.order_number,
		note: r.note
	}).catch(() => {})

	return r
}

export function deleteRecord(id) {
	const idx = state.records.findIndex(item => String(item.id) === String(id))
	if (idx > -1) {
		const r = state.records[idx]
		if (r.stockDeducted && r.productId) {
			const p = getProduct(r.productId)
			if (p) {
				p.total_quantity += r.stockDeducted
				p.qty = p.total_quantity
			}
		}
		state.records.splice(idx, 1)
		saveStore()
	}

	// 异步 API 删除
	salesApi.delete(id).catch(() => {})
}

export function getRecord(id) {
	return state.records.find(item => String(item.id) === String(id))
}

/* ---------------- 支付方式 (纯本地) ---------------- */

export function addPayMethod(name) {
	const trimmed = (name || '').trim()
	if (!trimmed) return null
	if (state.payMethods.some(m => m.name === trimmed)) return 'duplicate'
	const color = PAY_PALETTE[state.payMethods.length % PAY_PALETTE.length]
	const method = { id: genId('pm'), name: trimmed, color }
	state.payMethods.push(method)
	saveStore()
	return method
}

export function deletePayMethod(id) {
	const idx = state.payMethods.findIndex(m => String(m.id) === String(id))
	if (idx > -1) {
		state.payMethods.splice(idx, 1)
		saveStore()
	}
}

/* ---------------- 统计 ---------------- */

export function recordsOfMonth(year, month) {
	const prefix = `${year}-${pad(month)}`
	return state.records.filter(r => r.date && r.date.indexOf(prefix) === 0)
}

export function recordsOfDate(date) {
	return state.records.filter(r => r.date === date)
}

export function monthSummary(year, month) {
	const list = recordsOfMonth(year, month)
	let income = 0
	let expense = 0
	list.forEach(r => {
		if (r.type === 'income') income += r.amount
		else expense += r.amount
	})
	return { income, expense, balance: income - expense, count: list.length }
}

/* 近 n 日收入趋势（含今日） */
export function dailyTrend(n) {
	const result = []
	for (let i = n - 1; i >= 0; i--) {
		const d = new Date()
		d.setDate(d.getDate() - i)
		const date = formatDate(d)
		const list = recordsOfDate(date)
		let income = 0
		let expense = 0
		list.forEach(r => {
			if (r.type === 'income') income += r.amount
			else expense += r.amount
		})
		result.push({ date, label: `${d.getMonth() + 1}/${d.getDate()}`, income, expense })
	}
	return result
}

/* 支付方式占比（按金额） */
export function payMethodBreakdown() {
	const map = {}
	let total = 0
	state.records.forEach(r => {
		const key = r.payMethod || '其他'
		map[key] = (map[key] || 0) + r.amount
		total += r.amount
	})
	return state.payMethods
		.filter(m => map[m.name])
		.map(m => ({ name: m.name, color: m.color, amount: map[m.name], ratio: total ? map[m.name] / total : 0 }))
		.sort((a, b) => b.amount - a.amount)
}
