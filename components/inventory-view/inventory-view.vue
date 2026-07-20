<template>
	<view class="inv-view">
		<!-- ==================== 搜索区域 ==================== -->
		<view class="search-section">
			<!-- 关键词搜索栏 -->
			<view class="search-bar">
				<view class="search-icon-wrap">
					<uni-icons type="search" size="18" color="#9A9484"></uni-icons>
				</view>
				<input
					class="search-input"
					v-model="keyword"
					placeholder="搜索商品名称、供应商、订单号..."
					placeholder-style="color:#BFB8A8; font-size:26rpx;"
					confirm-type="search"
					@confirm="onSearch"
				/>
				<view v-if="keyword" class="search-clear press" @click="keyword = ''; onSearch()">
					<uni-icons type="clear" size="16" color="#BFB8A8"></uni-icons>
				</view>
			</view>

			<!-- 快速筛选行 -->
			<view class="filter-quick-row">
				<!-- 按分类 -->
				<view class="filter-dropdown-wrap">
					<view
						class="chip press chip-dropdown"
						:class="{ 'chip-active': activeCategory !== '全部' }"
						@click="toggleCategoryPanel"
					>
						<text class="chip-text">{{ activeCategory === '全部' ? '按分类' : activeCategory }}</text>
						<uni-icons
							:type="showCategoryPanel ? 'top' : 'bottom'"
							size="12"
							:color="activeCategory === '全部' ? '#9A9484' : '#F5F3EE'"
						></uni-icons>
					</view>
					<view v-if="showCategoryPanel" class="dropdown-panel">
						<view
							v-for="cat in categoryOptions"
							:key="cat"
							class="dropdown-item press"
							:class="{ 'dropdown-item-active': activeCategory === cat }"
							@click="selectCategory(cat)"
						>
							<text class="dropdown-item-text">{{ cat }}</text>
							<uni-icons v-if="activeCategory === cat" type="checkmarkempty" size="16" color="#2E4A7A"></uni-icons>
						</view>
					</view>
				</view>

				<!-- 价格区间 -->
				<view class="filter-dropdown-wrap">
					<view
						class="chip press chip-dropdown"
						:class="{ 'chip-active': priceMin !== '' || priceMax !== '' }"
						@click="togglePricePanel"
					>
						<text class="chip-text">{{ priceLabel }}</text>
						<uni-icons
							:type="showPricePanel ? 'top' : 'bottom'"
							size="12"
							:color="priceMin !== '' || priceMax !== '' ? '#F5F3EE' : '#9A9484'"
						></uni-icons>
					</view>
					<view v-if="showPricePanel" class="dropdown-panel dropdown-panel-price">
						<view class="price-range-row">
							<input
								class="price-input"
								v-model="priceMin"
								type="digit"
								placeholder="最低价"
								placeholder-style="color:#BFB8A8; font-size:24rpx;"
							/>
							<text class="price-sep">—</text>
							<input
								class="price-input"
								v-model="priceMax"
								type="digit"
								placeholder="最高价"
								placeholder-style="color:#BFB8A8; font-size:24rpx;"
							/>
						</view>
					</view>
				</view>

				<!-- 入库时间 -->
				<view class="filter-dropdown-wrap">
					<view
						class="chip press chip-dropdown"
						:class="{ 'chip-active': dateFrom || dateTo }"
						@click="toggleDatePanel"
					>
						<text class="chip-text">{{ dateLabel }}</text>
						<uni-icons
							:type="showDatePanel ? 'top' : 'bottom'"
							size="12"
							:color="dateFrom || dateTo ? '#F5F3EE' : '#9A9484'"
						></uni-icons>
					</view>
					<view v-if="showDatePanel" class="dropdown-panel dropdown-panel-date">
						<view class="date-row">
							<uni-datetime-picker
								v-model="dateFrom"
								type="date"
								placeholder="开始日期"
								:clear-icon="true"
							></uni-datetime-picker>
						</view>
						<view class="date-row">
							<uni-datetime-picker
								v-model="dateTo"
								type="date"
								placeholder="结束日期"
								:clear-icon="true"
							></uni-datetime-picker>
						</view>
					</view>
				</view>

				<!-- 展开/收起 -->
				<view class="chip press chip-toggle" :class="{ 'chip-active': showExtraFilters }" @click="showExtraFilters = !showExtraFilters">
					<uni-icons
						:type="showExtraFilters ? 'top' : 'bottom'"
						size="14"
						:color="showExtraFilters ? '#F5F3EE' : '#6B6558'"
					></uni-icons>
					<text class="chip-text">{{ showExtraFilters ? '收起筛选' : '展开筛选' }}</text>
				</view>
			</view>

			<!-- 额外筛选 -->
			<view v-if="showExtraFilters" class="filter-extra">
				<!-- 供应商筛选 -->
				<view class="extra-item">
					<text class="extra-label">供应商</text>
					<scroll-view scroll-x class="supplier-scroll" :show-scrollbar="false" enhanced>
						<view class="supplier-row">
							<view
								v-for="sup in supplierOptions"
								:key="sup"
								class="mini-chip press"
								:class="{ 'mini-chip-active': activeSupplier === sup }"
								@click="activeSupplier = activeSupplier === sup ? '' : sup"
							>
								<text class="mini-chip-text">{{ sup }}</text>
							</view>
						</view>
					</scroll-view>
				</view>

				<!-- 仅看低库存 -->
				<view class="extra-item extra-item-row">
					<text class="extra-label">仅看低库存</text>
					<switch
						:checked="onlyLow"
						color="#2E4A7A"
						@change="onlyLow = $event.detail.value"
					/>
				</view>
			</view>
		</view>

		<!-- ==================== 库存预警条 ==================== -->
		<view v-if="lowStock.length && !onlyLow" class="alert-bar press" @click="onlyLow = true">
			<view class="alert-icon-wrap">
				<uni-icons type="info-filled" size="16" color="#FFFFFF"></uni-icons>
			</view>
			<text class="alert-text">{{ lowStock.length }} 件商品库存不足 {{ threshold }} 件，点击查看</text>
			<uni-icons type="right" size="14" color="#C2452D"></uni-icons>
		</view>
		<view v-if="onlyLow" class="alert-bar alert-bar-active press" @click="onlyLow = false">
			<view class="alert-icon-wrap alert-icon-active">
				<uni-icons type="flag-filled" size="16" color="#FFFFFF"></uni-icons>
			</view>
			<text class="alert-text-active">正在查看低库存商品，点击返回全部</text>
			<uni-icons type="right" size="14" color="#FFFFFF"></uni-icons>
		</view>

		<!-- ==================== 汇总行 ==================== -->
		<view class="summary-row">
			<text class="summary-text">共 {{ filtered.length }} 款商品 · 合计 {{ totalQty }} 件</text>
			<text class="summary-text font-num">库存成本 ¥{{ totalValue }}</text>
		</view>

		<!-- ==================== 商品卡片网格 ==================== -->
		<scroll-view scroll-y class="list-scroll" :show-scrollbar="false" enhanced @scrolltolower="onLoadMore">
			<!-- 空状态 -->
			<view v-if="!filtered.length" class="empty-wrap">
				<view class="empty-illust">
					<view class="empty-rack">
						<view class="empty-rack-bar"></view>
						<view class="empty-rack-pole"></view>
						<view class="empty-rack-base"></view>
					</view>
					<view class="empty-hanger-wrap">
						<view class="empty-hanger"></view>
					</view>
				</view>
				<text class="empty-title font-display">衣橱空空如也</text>
				<text class="empty-desc">还没有匹配的商品，换个关键词试试</text>
				<text class="empty-desc">或点击右下角 + 入库新商品</text>
			</view>

			<!-- 卡片网格 -->
			<view v-else class="card-grid">
				<view
					v-for="(item, index) in filtered"
					:key="item.id"
					class="card press"
					:style="{ animationDelay: Math.min(index, 10) * 80 + 'ms' }"
					@click="openDetail(item)"
				>
					<!-- 商品图片 / 占位色块 -->
					<view class="card-img-wrap">
						<image
							v-if="item.image_url"
							class="card-img"
							:src="item.image_url"
							mode="aspectFill"
							lazy-load
						></image>
						<view v-else class="card-img-placeholder" :style="{ background: gradientForItem(item) }">
							<text class="card-img-letter font-display">{{ firstLetter(item.name) }}</text>
						</view>
						<!-- 低库存角标 -->
						<view v-if="item.total_quantity <= threshold" class="card-low-badge">
							<text class="card-low-badge-text">缺</text>
						</view>
					</view>

					<!-- 卡片信息 -->
					<view class="card-body">
						<text class="card-name">{{ item.name }}</text>

						<!-- 分类标签行 -->
						<view class="card-tags">
							<text class="card-tag">{{ item.category }}</text>
							<text v-if="item.sub_category" class="card-tag card-tag-sub">{{ item.sub_category }}</text>
						</view>

						<!-- 供应商 -->
						<text v-if="item.supplier" class="card-supplier">供应商：{{ item.supplier }}</text>

						<!-- 进价 & 订单号 -->
						<view class="card-meta-row">
							<text class="card-price font-num">进价 ¥{{ formatPrice(item.purchase_price) }}</text>
							<text class="card-order font-num">{{ item.order_number }}</text>
						</view>

						<!-- 尺码库存标签 -->
						<view v-if="sizeBadges(item).length" class="card-sizes">
							<text
								v-for="sb in sizeBadges(item)"
								:key="sb.size"
								class="size-badge"
							>{{ sb.size }}×{{ sb.qty }}</text>
						</view>

						<!-- 总库存 -->
						<view class="card-stock">
							<text class="card-stock-label">库存</text>
							<text
								class="card-stock-num font-num"
								:class="{ 'card-stock-low': item.total_quantity <= threshold }"
							>{{ item.total_quantity }}</text>
							<text class="card-stock-unit">件</text>
						</view>
					</view>
				</view>
			</view>

			<view class="list-tail"></view>
		</scroll-view>

		<!-- ==================== 详情底部弹窗 ==================== -->
		<view v-if="detailItem" class="overlay" @click="closeDetail">
			<view class="detail-sheet" @click.stop>
				<view class="detail-handle"></view>
				<view class="detail-scroll">
					<!-- 商品图片区 -->
					<view class="detail-img-wrap">
						<image
							v-if="detailItem.image_url"
							class="detail-img"
							:src="detailItem.image_url"
							mode="aspectFit"
						></image>
						<view v-else class="detail-img-placeholder" :style="{ background: gradientForItem(detailItem) }">
							<text class="detail-img-letter font-display">{{ firstLetter(detailItem.name) }}</text>
						</view>
					</view>

					<!-- 商品信息 -->
					<view class="detail-info">
						<text class="detail-name font-display">{{ detailItem.name }}</text>

						<view class="detail-tags">
							<text class="card-tag">{{ detailItem.category }}</text>
							<text v-if="detailItem.sub_category" class="card-tag card-tag-sub">{{ detailItem.sub_category }}</text>
						</view>

						<view class="detail-grid">
							<view class="detail-cell">
								<text class="detail-cell-label">进价</text>
								<text class="detail-cell-value font-num">¥{{ formatPrice(detailItem.purchase_price) }}</text>
							</view>
							<view class="detail-cell">
								<text class="detail-cell-label">总库存</text>
								<text
									class="detail-cell-value font-num"
									:class="{ 'card-stock-low': detailItem.total_quantity <= threshold }"
								>{{ detailItem.total_quantity }} 件</text>
							</view>
							<view class="detail-cell">
								<text class="detail-cell-label">供应商</text>
								<text class="detail-cell-value">{{ detailItem.supplier || '无' }}</text>
							</view>
							<view class="detail-cell">
								<text class="detail-cell-label">订单号</text>
								<text class="detail-cell-value font-num">{{ detailItem.order_number || '无' }}</text>
							</view>
							<view class="detail-cell">
								<text class="detail-cell-label">入库时间</text>
								<text class="detail-cell-value">{{ formatDate(detailItem.stock_in_time) }}</text>
							</view>
							<view class="detail-cell">
								<text class="detail-cell-label">尺码</text>
								<text class="detail-cell-value">{{ detailItem.size || '无' }}</text>
							</view>
						</view>

						<!-- 尺码详细 -->
						<view v-if="sizeBadges(detailItem).length" class="detail-size-detail">
							<text class="detail-section-title">各尺码库存</text>
							<view class="detail-size-row">
								<view v-for="sb in sizeBadges(detailItem)" :key="sb.size" class="detail-size-cell">
									<text class="detail-size-name">{{ sb.size }}</text>
									<text class="detail-size-qty font-num">{{ sb.qty }}</text>
								</view>
							</view>
						</view>
					</view>
				</view>

				<!-- 操作按钮 -->
				<view class="detail-actions">
					<view class="detail-btn detail-btn-edit press" @click="editItem(detailItem)">
						<uni-icons type="compose" size="18" color="#F5F3EE"></uni-icons>
						<text class="detail-btn-text">编辑</text>
					</view>
					<view class="detail-btn detail-btn-delete press" @click="confirmDelete(detailItem)">
						<uni-icons type="trash" size="18" color="#F5F3EE"></uni-icons>
						<text class="detail-btn-text">删除</text>
					</view>
				</view>
			</view>
		</view>
	</view>
</template>

<script>
import { getState, deleteProduct, lowStockProducts, LOW_STOCK_THRESHOLD, loadStore } from '@/common/store.js'
import { inventoryApi } from '@/common/api.js'

export default {
	name: 'inventory-view',
	data() {
		return {
			// 搜索 & 筛选
			keyword: '',
			activeCategory: '全部',
			activeSupplier: '',
			priceMin: '',
			priceMax: '',
			dateFrom: '',
			dateTo: '',
			onlyLow: false,
			showCategoryPanel: false,
			showPricePanel: false,
			showDatePanel: false,
			showExtraFilters: false,
			// 数据
			threshold: LOW_STOCK_THRESHOLD,
			products: [],
			lowStock: [],
			// 详情弹窗
			detailItem: null,
			// 分页
			page: 1,
			hasMore: true,
			loadingMore: false
		}
	},
	computed: {
		categoryOptions() {
			const cats = ['全部']
			this.products.forEach(p => {
				if (p.category && !cats.includes(p.category)) cats.push(p.category)
			})
			return cats
		},
		supplierOptions() {
			const sups = []
			this.products.forEach(p => {
				if (p.supplier && !sups.includes(p.supplier)) sups.push(p.supplier)
			})
			return sups
		},
		priceLabel() {
			if (this.priceMin && this.priceMax) return `¥${this.priceMin}-¥${this.priceMax}`
			if (this.priceMin) return `≥¥${this.priceMin}`
			if (this.priceMax) return `≤¥${this.priceMax}`
			return '价格区间'
		},
		dateLabel() {
			if (this.dateFrom && this.dateTo) return `${this.dateFrom} ~ ${this.dateTo}`
			if (this.dateFrom) return `自 ${this.dateFrom}`
			if (this.dateTo) return `至 ${this.dateTo}`
			return '入库时间'
		},
		filtered() {
			let list = this.products.slice()

			// 关键词：name, supplier, order_number
			const kw = this.keyword.trim().toLowerCase()
			if (kw) {
				list = list.filter(p => {
					return (
						(p.name && p.name.toLowerCase().indexOf(kw) > -1) ||
						(p.supplier && p.supplier.toLowerCase().indexOf(kw) > -1) ||
						(p.order_number && p.order_number.toLowerCase().indexOf(kw) > -1)
					)
				})
			}

			// 分类
			if (this.activeCategory !== '全部') {
				list = list.filter(p => p.category === this.activeCategory)
			}

			// 供应商
			if (this.activeSupplier) {
				list = list.filter(p => p.supplier === this.activeSupplier)
			}

			// 价格区间
			const pMin = parseFloat(this.priceMin)
			const pMax = parseFloat(this.priceMax)
			if (!isNaN(pMin)) {
				list = list.filter(p => p.purchase_price >= pMin)
			}
			if (!isNaN(pMax)) {
				list = list.filter(p => p.purchase_price <= pMax)
			}

			// 入库时间范围
			if (this.dateFrom) {
				list = list.filter(p => p.stock_in_time && p.stock_in_time >= this.dateFrom)
			}
			if (this.dateTo) {
				list = list.filter(p => p.stock_in_time && p.stock_in_time <= this.dateTo)
			}

			// 仅低库存
			if (this.onlyLow) {
				list = list.filter(p => p.total_quantity <= this.threshold)
			}

			return list
		},
		totalQty() {
			return this.filtered.reduce((sum, p) => sum + (p.total_quantity || 0), 0)
		},
		totalValue() {
			return this.filtered.reduce((sum, p) => sum + (p.total_quantity || 0) * (p.purchase_price || 0), 0)
		}
	},
	created() {
		this.reload()
	},
	methods: {
		reload() {
			loadStore()
			const state = getState()
			this.products = (state.products || []).slice()
			this.lowStock = lowStockProducts()
		},

		onSearch() {
			// 本地过滤即可，也可调用 API 搜索
		},

		onLoadMore() {
			// 预留分页加载
		},

		// ----- 筛选面板 -----
		toggleCategoryPanel() {
			this.showCategoryPanel = !this.showCategoryPanel
			this.showPricePanel = false
			this.showDatePanel = false
		},
		togglePricePanel() {
			this.showPricePanel = !this.showPricePanel
			this.showCategoryPanel = false
			this.showDatePanel = false
		},
		toggleDatePanel() {
			this.showDatePanel = !this.showDatePanel
			this.showCategoryPanel = false
			this.showPricePanel = false
		},
		selectCategory(cat) {
			this.activeCategory = cat
			this.showCategoryPanel = false
		},

		// ----- 工具函数 -----
		firstLetter(str) {
			if (!str) return '?'
			return str.charAt(0)
		},
		gradientForItem(item) {
			// 基于名称生成稳定的渐变色
			const gradients = [
				'linear-gradient(135deg, #2E4A7A 0%, #4A6FA5 100%)',
				'linear-gradient(135deg, #3E5C4B 0%, #5A7D6A 100%)',
				'linear-gradient(135deg, #8A6D3B 0%, #B08D57 100%)',
				'linear-gradient(135deg, #4A6FA5 0%, #9BB4C8 100%)',
				'linear-gradient(135deg, #B5502F 0%, #D4A574 100%)',
				'linear-gradient(135deg, #22304A 0%, #2E4A7A 100%)',
				'linear-gradient(135deg, #6B4F3A 0%, #8A6D3B 100%)',
				'linear-gradient(135deg, #3E7C59 0%, #4A6FA5 100%)'
			]
			const idx = item.name ? item.name.charCodeAt(0) % gradients.length : 0
			return gradients[idx]
		},
		sizeBadges(item) {
			if (!item.size_quantity) {
				// 兼容旧数据模型：size 是逗号分隔或单个值
				if (item.size && item.total_quantity !== undefined) {
					return [{ size: item.size, qty: item.total_quantity }]
				}
				return []
			}
			try {
				const parsed = typeof item.size_quantity === 'string' ? JSON.parse(item.size_quantity) : item.size_quantity
				return Object.keys(parsed).map(k => ({ size: k, qty: parsed[k] }))
			} catch (e) {
				return []
			}
		},
		formatPrice(val) {
			if (val === null || val === undefined || val === '') return '0.00'
			return Number(val).toFixed(2)
		},
		formatDate(dateStr) {
			if (!dateStr) return '未知'
			// 可能是 "YYYY-MM-DD" 或 "YYYY-MM-DD HH:mm:ss"
			return dateStr.split(' ')[0]
		},

		// ----- 详情弹窗 -----
		openDetail(item) {
			this.detailItem = item
		},
		closeDetail() {
			this.detailItem = null
		},

		// ----- 操作 -----
		editItem(item) {
			this.closeDetail()
			uni.navigateTo({ url: `/pages/stock-add/stock-add?id=${item.id}` })
		},
		confirmDelete(item) {
			uni.showModal({
				title: '删除商品',
				content: `确定删除「${item.name}」吗？删除后不可恢复。`,
				confirmColor: '#C2452D',
				success: (res) => {
					if (res.confirm) {
						deleteProduct(item.id)
						this.reload()
						this.closeDetail()
						uni.showToast({ title: '已删除', icon: 'none' })
					}
				}
			})
		},

		// ----- 点击外部关闭面板 -----
		closeAllPanels() {
			this.showCategoryPanel = false
			this.showPricePanel = false
			this.showDatePanel = false
		}
	}
}
</script>

<style lang="scss" scoped>
/* ==================== 全局变量 ==================== */
$bg: #F7F4EF;
$text: #1A2744;
$text-secondary: #6B6558;
$text-muted: #9A9484;
$text-placeholder: #BFB8A8;
$primary: #2E4A7A;
$primary-light: #4A6FA5;
$accent: #D4A574;
$danger: #C2452D;
$border: #E3DED2;
$card-bg: #FFFFFF;
$chip-bg: #F0EDE5;
$radius-sm: 8rpx;
$radius-md: 12rpx;
$radius-lg: 16rpx;
$shadow-card: 0 4rpx 20rpx rgba(26, 39, 68, 0.06);
$shadow-card-hover: 0 8rpx 32rpx rgba(26, 39, 68, 0.12);

.inv-view {
	display: flex;
	flex-direction: column;
	height: 100%;
	background-color: $bg;
}

/* ==================== 搜索区域 ==================== */
.search-section {
	padding: 16rpx 24rpx;
	background-color: $bg;
}

.search-bar {
	display: flex;
	align-items: center;
	background-color: $card-bg;
	border-radius: $radius-lg;
	padding: 0 20rpx;
	height: 72rpx;
	border: 1rpx solid $border;
	transition: border-color 0.2s;

	&:focus-within {
		border-color: $primary;
	}
}

.search-icon-wrap {
	width: 36rpx;
	height: 36rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	margin-right: 12rpx;
	flex-shrink: 0;
}

.search-input {
	flex: 1;
	height: 72rpx;
	font-size: 26rpx;
	color: $text;
	background: transparent;
}

.search-clear {
	width: 36rpx;
	height: 36rpx;
	display: flex;
	align-items: center;
	justify-content: center;
	margin-left: 8rpx;
	flex-shrink: 0;
}

/* ----- 快速筛选行 ----- */
.filter-quick-row {
	display: flex;
	align-items: center;
	gap: 12rpx;
	margin-top: 16rpx;
	overflow-x: auto;
	white-space: nowrap;

	&::-webkit-scrollbar {
		display: none;
	}
}

.chip {
	display: inline-flex;
	align-items: center;
	gap: 6rpx;
	padding: 12rpx 20rpx;
	border-radius: $radius-sm;
	background-color: $card-bg;
	border: 1rpx solid $border;
	flex-shrink: 0;
	transition: all 0.2s;
}

.chip-text {
	font-size: 24rpx;
	color: $text-secondary;
	white-space: nowrap;
}

.chip-active {
	background-color: $primary;
	border-color: $primary;

	.chip-text {
		color: #F5F3EE;
		font-weight: 600;
	}
}

.chip-toggle {
	min-width: auto;
}

/* ----- 下拉面板 ----- */
.filter-dropdown-wrap {
	position: relative;
	flex-shrink: 0;
}

.dropdown-panel {
	position: absolute;
	top: calc(100% + 8rpx);
	left: 0;
	z-index: 100;
	background-color: $card-bg;
	border-radius: $radius-md;
	box-shadow: 0 8rpx 32rpx rgba(26, 39, 68, 0.12);
	min-width: 260rpx;
	padding: 12rpx 0;
	max-height: 480rpx;
	overflow-y: auto;
}

.dropdown-item {
	display: flex;
	align-items: center;
	justify-content: space-between;
	padding: 16rpx 24rpx;
}

.dropdown-item-text {
	font-size: 26rpx;
	color: $text;
}

.dropdown-item-active {
	background-color: rgba(46, 74, 122, 0.06);

	.dropdown-item-text {
		color: $primary;
		font-weight: 600;
	}
}

.dropdown-panel-price {
	padding: 20rpx 24rpx;
	min-width: 300rpx;
}

.price-range-row {
	display: flex;
	align-items: center;
	gap: 16rpx;
}

.price-input {
	flex: 1;
	height: 56rpx;
	border: 1rpx solid $border;
	border-radius: $radius-sm;
	padding: 0 14rpx;
	font-size: 24rpx;
	color: $text;
	background-color: $bg;
	text-align: center;
}

.price-sep {
	font-size: 22rpx;
	color: $text-muted;
	flex-shrink: 0;
}

.dropdown-panel-date {
	padding: 16rpx 20rpx;
	min-width: 340rpx;
}

.date-row {
	margin-bottom: 12rpx;

	&:last-child {
		margin-bottom: 0;
	}
}

/* ----- 额外筛选 ----- */
.filter-extra {
	margin-top: 16rpx;
	padding: 20rpx;
	background-color: $card-bg;
	border-radius: $radius-md;
	border: 1rpx solid $border;
}

.extra-item {
	margin-bottom: 16rpx;

	&:last-child {
		margin-bottom: 0;
	}
}

.extra-item-row {
	display: flex;
	align-items: center;
	justify-content: space-between;
}

.extra-label {
	font-size: 24rpx;
	color: $text-secondary;
	font-weight: 500;
}

.supplier-scroll {
	white-space: nowrap;
	height: 52rpx;
	margin-top: 12rpx;
}

.supplier-row {
	display: inline-flex;
	gap: 12rpx;
	align-items: center;
}

.mini-chip {
	padding: 8rpx 18rpx;
	border-radius: 6rpx;
	background-color: $chip-bg;
	flex-shrink: 0;
}

.mini-chip-text {
	font-size: 22rpx;
	color: $text-secondary;
}

.mini-chip-active {
	background-color: rgba(46, 74, 122, 0.12);
	border: 1rpx solid $primary;

	.mini-chip-text {
		color: $primary;
		font-weight: 600;
	}
}

/* ==================== 库存预警条 ==================== */
.alert-bar {
	display: flex;
	align-items: center;
	gap: 10rpx;
	margin: 4rpx 24rpx 0;
	padding: 16rpx 20rpx;
	border-radius: $radius-sm;
	background-color: rgba(194, 69, 45, 0.08);
	border: 1rpx dashed $danger;
}

.alert-icon-wrap {
	width: 32rpx;
	height: 32rpx;
	border-radius: 50%;
	background-color: $danger;
	display: flex;
	align-items: center;
	justify-content: center;
	flex-shrink: 0;
}

.alert-icon-active {
	background-color: transparent;
}

.alert-text {
	flex: 1;
	font-size: 24rpx;
	color: $danger;
}

.alert-text-active {
	flex: 1;
	font-size: 24rpx;
	color: #FFFFFF;
}

.alert-bar-active {
	background-color: $danger;
	border: none;
}

/* ==================== 汇总行 ==================== */
.summary-row {
	display: flex;
	justify-content: space-between;
	align-items: center;
	padding: 20rpx 28rpx 8rpx;
}

.summary-text {
	font-size: 22rpx;
	color: $text-muted;
	letter-spacing: 1rpx;
}

.font-num {
	font-variant-numeric: tabular-nums;
	font-family: 'SF Mono', 'Menlo', 'Monaco', 'Consolas', monospace;
}

/* ==================== 列表滚动区 ==================== */
.list-scroll {
	flex: 1;
	padding: 0 24rpx;
	box-sizing: border-box;
}

/* ----- 空状态 ----- */
.empty-wrap {
	display: flex;
	flex-direction: column;
	align-items: center;
	padding: 100rpx 0;
}

.empty-illust {
	position: relative;
	width: 160rpx;
	height: 180rpx;
	margin-bottom: 32rpx;
}

.empty-rack {
	position: absolute;
	bottom: 0;
	left: 50%;
	transform: translateX(-50%);
	display: flex;
	flex-direction: column;
	align-items: center;
}

.empty-rack-bar {
	width: 140rpx;
	height: 8rpx;
	border-radius: 4rpx;
	background-color: #CFC9BB;
}

.empty-rack-pole {
	width: 6rpx;
	height: 80rpx;
	background-color: #CFC9BB;
	margin-top: -2rpx;
}

.empty-rack-base {
	width: 60rpx;
	height: 12rpx;
	border-radius: 4rpx;
	background-color: #CFC9BB;
	margin-top: -2rpx;
}

.empty-hanger-wrap {
	position: absolute;
	top: 40rpx;
	left: 50%;
	transform: translateX(-50%);
}

.empty-hanger {
	width: 48rpx;
	height: 48rpx;
	border: 4rpx solid #CFC9BB;
	border-radius: 50% 50% 50% 50% / 60% 60% 40% 40%;
	border-bottom: none;
	position: relative;

	&::after {
		content: '';
		position: absolute;
		top: 12rpx;
		left: 8rpx;
		width: 28rpx;
		height: 30rpx;
		border: 3rpx solid #CFC9BB;
		border-radius: 4rpx 4rpx 0 0;
		border-bottom: none;
	}
}

.empty-title {
	font-size: 32rpx;
	font-weight: 700;
	color: $text;
	margin-bottom: 12rpx;
}

.empty-desc {
	font-size: 24rpx;
	color: $text-muted;
	line-height: 1.8;
}

.font-display {
	font-family: Georgia, 'Times New Roman', serif;
}

/* ==================== 卡片网格 ==================== */
.card-grid {
	display: flex;
	flex-wrap: wrap;
	gap: 20rpx;
	padding-top: 8rpx;
}

.card {
	width: calc(50% - 10rpx);
	background-color: $card-bg;
	border-radius: $radius-lg;
	overflow: hidden;
	box-shadow: $shadow-card;
	transition: transform 0.25s ease, box-shadow 0.25s ease;
	animation: cardRiseIn 0.55s ease both;

	&:active {
		transform: scale(0.97);
		box-shadow: $shadow-card-hover;
	}
}

@keyframes cardRiseIn {
	from {
		opacity: 0;
		transform: translateY(40rpx);
	}
	to {
		opacity: 1;
		transform: translateY(0);
	}
}

/* ----- 图片区 ----- */
.card-img-wrap {
	position: relative;
	width: 100%;
	height: 280rpx;
	overflow: hidden;
}

.card-img {
	width: 100%;
	height: 100%;
	display: block;
}

.card-img-placeholder {
	width: 100%;
	height: 100%;
	display: flex;
	align-items: center;
	justify-content: center;
}

.card-img-letter {
	font-size: 72rpx;
	font-weight: 700;
	color: rgba(255, 255, 255, 0.55);
	text-shadow: 0 2rpx 8rpx rgba(0, 0, 0, 0.15);
}

.card-low-badge {
	position: absolute;
	top: 12rpx;
	right: 12rpx;
	width: 40rpx;
	height: 40rpx;
	border-radius: 50%;
	background-color: $danger;
	display: flex;
	align-items: center;
	justify-content: center;
	box-shadow: 0 2rpx 8rpx rgba(194, 69, 45, 0.35);
}

.card-low-badge-text {
	font-size: 20rpx;
	color: #FFFFFF;
	font-weight: 700;
}

/* ----- 卡片内容 ----- */
.card-body {
	padding: 18rpx 20rpx 20rpx;
}

.card-name {
	font-size: 28rpx;
	font-weight: 700;
	color: $text;
	display: -webkit-box;
	-webkit-box-orient: vertical;
	-webkit-line-clamp: 1;
	overflow: hidden;
	line-height: 1.4;
}

.card-tags {
	display: flex;
	gap: 8rpx;
	margin-top: 10rpx;
	flex-wrap: wrap;
}

.card-tag {
	font-size: 20rpx;
	color: $primary;
	background-color: rgba(46, 74, 122, 0.08);
	padding: 4rpx 12rpx;
	border-radius: 4rpx;
}

.card-tag-sub {
	color: $accent;
	background-color: rgba(212, 165, 116, 0.12);
}

.card-supplier {
	font-size: 20rpx;
	color: $text-muted;
	margin-top: 8rpx;
	display: block;
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
}

.card-meta-row {
	display: flex;
	justify-content: space-between;
	align-items: baseline;
	margin-top: 10rpx;
}

.card-price {
	font-size: 28rpx;
	font-weight: 700;
	color: $text;
}

.card-order {
	font-size: 18rpx;
	color: $text-muted;
	max-width: 120rpx;
	overflow: hidden;
	text-overflow: ellipsis;
	white-space: nowrap;
}

/* ----- 尺码标签 ----- */
.card-sizes {
	display: flex;
	gap: 8rpx;
	margin-top: 10rpx;
	flex-wrap: wrap;
}

.size-badge {
	font-size: 20rpx;
	color: $text-secondary;
	background-color: $chip-bg;
	padding: 4rpx 12rpx;
	border-radius: 4rpx;
}

/* ----- 库存 ----- */
.card-stock {
	display: flex;
	align-items: baseline;
	gap: 6rpx;
	margin-top: 12rpx;
}

.card-stock-label {
	font-size: 20rpx;
	color: $text-muted;
}

.card-stock-num {
	font-size: 32rpx;
	font-weight: 700;
	color: $primary;
}

.card-stock-low {
	color: $danger;
}

.card-stock-unit {
	font-size: 20rpx;
	color: $text-muted;
}

/* ==================== 详情底部弹窗 ==================== */
.overlay {
	position: fixed;
	top: 0;
	left: 0;
	right: 0;
	bottom: 0;
	z-index: 1000;
	background-color: rgba(26, 39, 68, 0.45);
	display: flex;
	align-items: flex-end;
	animation: overlayIn 0.3s ease;
}

@keyframes overlayIn {
	from { opacity: 0; }
	to { opacity: 1; }
}

.detail-sheet {
	width: 100%;
	max-height: 85vh;
	background-color: $bg;
	border-radius: 24rpx 24rpx 0 0;
	display: flex;
	flex-direction: column;
	animation: sheetUp 0.35s ease;
}

@keyframes sheetUp {
	from { transform: translateY(100%); }
	to { transform: translateY(0); }
}

.detail-handle {
	width: 64rpx;
	height: 8rpx;
	border-radius: 4rpx;
	background-color: #CFC9BB;
	margin: 16rpx auto 0;
	flex-shrink: 0;
}

.detail-scroll {
	flex: 1;
	overflow-y: auto;
	padding: 0 32rpx;
}

.detail-img-wrap {
	width: 100%;
	height: 400rpx;
	border-radius: $radius-md;
	overflow: hidden;
	margin-top: 24rpx;
}

.detail-img {
	width: 100%;
	height: 100%;
	display: block;
}

.detail-img-placeholder {
	width: 100%;
	height: 100%;
	display: flex;
	align-items: center;
	justify-content: center;
}

.detail-img-letter {
	font-size: 120rpx;
	font-weight: 700;
	color: rgba(255, 255, 255, 0.5);
	text-shadow: 0 4rpx 16rpx rgba(0, 0, 0, 0.15);
}

.detail-info {
	padding: 28rpx 0 40rpx;
}

.detail-name {
	font-size: 36rpx;
	font-weight: 700;
	color: $text;
	display: block;
}

.detail-tags {
	display: flex;
	gap: 10rpx;
	margin-top: 14rpx;
}

.detail-grid {
	display: flex;
	flex-wrap: wrap;
	margin-top: 28rpx;
	padding: 20rpx;
	background-color: $card-bg;
	border-radius: $radius-md;
}

.detail-cell {
	width: 50%;
	padding: 12rpx 0;
}

.detail-cell-label {
	font-size: 22rpx;
	color: $text-muted;
	display: block;
	margin-bottom: 6rpx;
}

.detail-cell-value {
	font-size: 26rpx;
	color: $text;
	font-weight: 500;
}

.detail-section-title {
	font-size: 22rpx;
	color: $text-muted;
	display: block;
	margin-top: 24rpx;
	margin-bottom: 12rpx;
}

.detail-size-detail {
	margin-top: 4rpx;
}

.detail-size-row {
	display: flex;
	gap: 12rpx;
	flex-wrap: wrap;
}

.detail-size-cell {
	background-color: $card-bg;
	border-radius: $radius-sm;
	padding: 12rpx 24rpx;
	display: flex;
	flex-direction: column;
	align-items: center;
	gap: 4rpx;
}

.detail-size-name {
	font-size: 20rpx;
	color: $text-muted;
}

.detail-size-qty {
	font-size: 28rpx;
	font-weight: 700;
	color: $primary;
}

/* ----- 操作按钮 ----- */
.detail-actions {
	display: flex;
	gap: 24rpx;
	padding: 20rpx 32rpx calc(32rpx + env(safe-area-inset-bottom));
	flex-shrink: 0;
}

.detail-btn {
	flex: 1;
	height: 88rpx;
	border-radius: $radius-md;
	display: flex;
	align-items: center;
	justify-content: center;
	gap: 10rpx;
	transition: transform 0.15s ease, opacity 0.15s ease;

	&:active {
		transform: scale(0.96);
		opacity: 0.9;
	}
}

.detail-btn-edit {
	background-color: $primary;
}

.detail-btn-delete {
	background-color: $danger;
}

.detail-btn-text {
	font-size: 30rpx;
	color: #F5F3EE;
	font-weight: 600;
}

/* ==================== 底部留白 ==================== */
.list-tail {
	height: 180rpx;
}

/* ==================== 通用交互 ==================== */
.press {
	transition: transform 0.15s ease, opacity 0.15s ease;

	&:active {
		transform: scale(0.95);
		opacity: 0.85;
	}
}

/* ==================== 响应式：窄屏单列 ==================== */
/* 在 uni-app 小程序的 Windows 端按需触发，media query 在不支持的环境会自动忽略 */
@media screen and (max-width: 400px) {
	.card {
		width: 100%;
	}
}
</style>
