<template>
	<scroll-view scroll-y class="view" :show-scrollbar="false" enhanced>
		<!-- 月度统计 -->
		<view class="month-stat card">
			<view class="stat-cell">
				<text class="stat-label">收入</text>
				<text class="stat-num font-display income font-num">¥{{ summary.income }}</text>
			</view>
			<view class="stat-divider"></view>
			<view class="stat-cell">
				<text class="stat-label">支出</text>
				<text class="stat-num font-display expense font-num">¥{{ summary.expense }}</text>
			</view>
			<view class="stat-divider"></view>
			<view class="stat-cell">
				<text class="stat-label">结余</text>
				<text class="stat-num font-display balance font-num">¥{{ summary.balance }}</text>
			</view>
		</view>

		<!-- 蓝染拼布日历 -->
		<view class="calendar card">
			<view class="cal-head">
				<view class="cal-arrow press" @click="shiftMonth(-1)">
					<uni-icons type="left" size="18" color="#6B6558"></uni-icons>
				</view>
				<view class="cal-title-wrap">
					<text class="cal-title font-display">{{ year }}年{{ month }}月</text>
					<text class="cal-sub">染色越深 · 交易越活跃</text>
				</view>
				<view class="cal-arrow press" @click="shiftMonth(1)">
					<uni-icons type="right" size="18" color="#6B6558"></uni-icons>
				</view>
			</view>

			<view class="cal-week">
				<text v-for="w in weekNames" :key="w" class="cal-week-name">{{ w }}</text>
			</view>

			<view class="cal-grid">
				<view
					v-for="cell in cells"
					:key="cell.key"
					class="cal-cell"
					:class="{
						'cal-blank': !cell.day,
						'cal-today': cell.isToday,
						'cal-selected': cell.day && selectedDate === cell.date
					}"
					:style="cell.day ? { backgroundColor: dyeColor(cell.total) } : {}"
					@click="cell.day && pickDate(cell.date)"
				>
					<text
						v-if="cell.day"
						class="cal-day"
						:class="{ 'cal-day-dyed': cell.total > 0 && dyeLevel(cell.total) >= 3 }"
					>{{ cell.day }}</text>
				</view>
			</view>

			<!-- 色阶图例 -->
			<view class="cal-legend">
				<text class="legend-label">冷清</text>
				<view v-for="i in 5" :key="i" class="legend-patch" :style="{ backgroundColor: dyeColor(maxTotal * i / 5) }"></view>
				<text class="legend-label">忙碌</text>
			</view>
		</view>

		<!-- 当日/全部记录 -->
		<view class="record-head">
			<text class="record-title">{{ selectedDate ? selectedDate + ' 的交易' : '最近交易' }}</text>
			<view v-if="selectedDate" class="record-clear press" @click="selectedDate = ''">
				<text class="record-clear-text">查看全部</text>
			</view>
		</view>

		<view v-if="!shownRecords.length" class="empty">
			<uni-icons type="compose" size="48" color="#CFC9BB"></uni-icons>
			<text class="empty-title">{{ selectedDate ? '这一天还没有记账' : '还没有交易记录' }}</text>
			<text class="empty-desc">点右下角 + 记下第一笔</text>
		</view>

		<uni-swipe-action v-else>
			<uni-swipe-action-item
				v-for="(item, index) in shownRecords"
				:key="item.id"
				:right-options="swipeOptions"
				@click="onSwipe($event, item)"
			>
				<view class="record card rise-in" :style="{ animationDelay: Math.min(index, 8) * 50 + 'ms' }" @click="editItem(item)">
					<view class="record-mark" :class="item.type === 'income' ? 'mark-in' : 'mark-out'">
						<text class="record-mark-text">{{ item.type === 'income' ? '收' : '支' }}</text>
					</view>
					<view class="record-main">
						<text class="record-name">{{ item.product_name || item.productName || item.note || '未关联商品' }}</text>
						<view class="record-meta">
							<text class="record-meta-text">{{ item.date }}</text>
							<view class="pay-badge">
								<view class="pay-dot" :style="{ backgroundColor: payColor(item.payMethod) }"></view>
								<text class="record-meta-text">{{ item.payMethod }}</text>
							</view>
							<text v-if="item.stockDeducted" class="record-meta-text deduct">已扣库存</text>
						</view>
					</view>
					<view class="record-amount-wrap">
						<view class="record-amount-row">
							<text class="record-amount font-num" :class="item.type === 'income' ? 'amount-in' : 'amount-out'">
								{{ item.type === 'income' ? '+' : '-' }}{{ item.amount }}
							</text>
							<text v-if="item.discount > 0" class="discount-badge font-num">-¥{{ item.discount }}</text>
						</view>
						<text v-if="item.profit > 0 && item.type === 'income'" class="profit-text font-num">利润 ¥{{ item.profit }}</text>
					</view>
				</view>
			</uni-swipe-action-item>
		</uni-swipe-action>
		<view class="list-tail"></view>
	</scroll-view>
</template>

<script>
	import {
		getState,
		loadStore,
		deleteRecord,
		recordsOfMonth,
		recordsOfDate,
		monthSummary,
		formatDate
	} from '@/common/store.js'
	import { inventoryApi, salesApi } from '@/common/api.js'

	export default {
		name: 'ledger-view',
		data() {
			const now = new Date()
			return {
				year: now.getFullYear(),
				month: now.getMonth() + 1,
				selectedDate: '',
				weekNames: ['一', '二', '三', '四', '五', '六', '日'],
				summary: { income: 0, expense: 0, balance: 0 },
				monthRecords: [],
				swipeOptions: [
					{ text: '编辑', style: { backgroundColor: '#2E4A7A' } },
					{ text: '删除', style: { backgroundColor: '#C2452D' } }
				]
			}
		},
		computed: {
			/* 当月每日交易总额映射 */
			dailyTotals() {
				const map = {}
				this.monthRecords.forEach(r => {
					map[r.date] = (map[r.date] || 0) + r.amount
				})
				return map
			},
			maxTotal() {
				const values = Object.values(this.dailyTotals)
				return values.length ? Math.max.apply(null, values) : 0
			},
			cells() {
				const list = []
				const first = new Date(this.year, this.month - 1, 1)
				// 周一为一周起点
				const offset = (first.getDay() + 6) % 7
				const days = new Date(this.year, this.month, 0).getDate()
				const todayStr = formatDate(new Date())
				for (let i = 0; i < offset; i++) {
					list.push({ key: 'b' + i, day: 0 })
				}
				for (let d = 1; d <= days; d++) {
					const date = `${this.year}-${String(this.month).padStart(2, '0')}-${String(d).padStart(2, '0')}`
					list.push({
						key: date,
						day: d,
						date,
						total: this.dailyTotals[date] || 0,
						isToday: date === todayStr
					})
				}
				return list
			},
			shownRecords() {
				const list = this.selectedDate ? recordsOfDate(this.selectedDate) : getState().records
				return list.slice(0, 50)
			}
		},
		created() {
			this.reload()
		},
		methods: {
			reload() {
				this.summary = monthSummary(this.year, this.month)
				this.monthRecords = recordsOfMonth(this.year, this.month)
				// Async refresh from API
				loadStore()
			},
			shiftMonth(delta) {
				let m = this.month + delta
				let y = this.year
				if (m < 1) { m = 12; y -= 1 }
				if (m > 12) { m = 1; y += 1 }
				this.year = y
				this.month = m
				this.selectedDate = ''
				this.reload()
			},
			pickDate(date) {
				this.selectedDate = this.selectedDate === date ? '' : date
			},
			/* 蓝染色阶：5 档深度 */
			dyeLevel(total) {
				if (!total || !this.maxTotal) return 0
				const ratio = total / this.maxTotal
				if (ratio <= 0.2) return 1
				if (ratio <= 0.4) return 2
				if (ratio <= 0.6) return 3
				if (ratio <= 0.8) return 4
				return 5
			},
			dyeColor(total) {
				const level = this.dyeLevel(total)
				if (!level) return '#FFFFFF'
				const alphas = [0, 0.16, 0.32, 0.52, 0.74, 0.95]
				return `rgba(46, 74, 122, ${alphas[level]})`
			},
			payColor(name) {
				const m = getState().payMethods.find(item => item.name === name)
				return m ? m.color : '#9A9484'
			},
			onSwipe(e, item) {
				if (e.index === 0) {
					this.editItem(item)
				} else if (e.index === 1) {
					uni.showModal({
						title: '删除记录',
						content: `确定删除这笔${item.type === 'income' ? '收入' : '支出'} ¥${item.amount} 吗？${item.stockDeducted ? '删除后库存将回补。' : ''}`,
						confirmColor: '#C2452D',
						success: (res) => {
							if (res.confirm) {
								deleteRecord(item.id)
								this.reload()
								uni.showToast({ title: '已删除', icon: 'none' })
							}
						}
					})
				}
			},
			editItem(item) {
				uni.navigateTo({ url: `/pages/record-add/record-add?id=${item.id}` })
			}
		}
	}
</script>

<style lang="scss" scoped>
	.view {
		height: 100%;
		padding: 0 24rpx;
		box-sizing: border-box;
	}

	/* 月度统计 */
	.month-stat {
		display: flex;
		align-items: center;
		padding: 28rpx 0;
		margin-bottom: 20rpx;
	}

	.stat-cell {
		flex: 1;
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.stat-label {
		font-size: 20rpx;
		color: #9A9484;
		letter-spacing: 4rpx;
		margin-bottom: 8rpx;
	}

	.stat-num {
		font-size: 36rpx;
		font-weight: 700;
	}

	.income { color: #3E7C59; }
	.expense { color: #C2452D; }
	.balance { color: #2E4A7A; }

	.stat-divider {
		width: 0;
		height: 48rpx;
		border-left: 1rpx dashed #CFC9BB;
	}

	/* 日历 */
	.calendar {
		padding: 28rpx 24rpx 20rpx;
		margin-bottom: 20rpx;
	}

	.cal-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		margin-bottom: 20rpx;
	}

	.cal-arrow {
		width: 56rpx;
		height: 56rpx;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.cal-title-wrap {
		display: flex;
		flex-direction: column;
		align-items: center;
	}

	.cal-title {
		font-size: 34rpx;
		font-weight: 700;
		color: #1B2740;
		letter-spacing: 2rpx;
	}

	.cal-sub {
		font-size: 18rpx;
		color: #9A9484;
		letter-spacing: 2rpx;
		margin-top: 4rpx;
	}

	.cal-week {
		display: flex;
		margin-bottom: 12rpx;
	}

	.cal-week-name {
		flex: 1;
		text-align: center;
		font-size: 20rpx;
		color: #9A9484;
	}

	.cal-grid {
		display: flex;
		flex-wrap: wrap;
	}

	.cal-cell {
		width: 14.2857%;
		height: 72rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		box-sizing: border-box;
		border-radius: 6rpx;
		border: 3rpx solid #FFFFFF;
		transition: transform 0.15s ease;
	}

	.cal-blank {
		background-color: transparent !important;
		border-color: transparent;
	}

	.cal-today {
		border-color: rgba(46, 74, 122, 0.35);
	}

	/* 选中的布片：缝线描边 */
	.cal-selected {
		border: 3rpx dashed #1B2740 !important;
		transform: scale(1.08);
	}

	.cal-day {
		font-size: 24rpx;
		color: #1B2740;
	}

	.cal-day-dyed {
		color: #F5F3EE;
	}

	.cal-legend {
		display: flex;
		align-items: center;
		justify-content: flex-end;
		gap: 8rpx;
		margin-top: 16rpx;
	}

	.legend-label {
		font-size: 18rpx;
		color: #9A9484;
	}

	.legend-patch {
		width: 24rpx;
		height: 24rpx;
		border-radius: 4rpx;
	}

	/* 记录列表 */
	.record-head {
		display: flex;
		align-items: center;
		justify-content: space-between;
		padding: 8rpx 8rpx 16rpx;
	}

	.record-title {
		font-size: 24rpx;
		font-weight: 600;
		color: #6B6558;
		letter-spacing: 2rpx;
	}

	.record-clear-text {
		font-size: 22rpx;
		color: #2E4A7A;
	}

	.record {
		display: flex;
		align-items: center;
		padding: 24rpx;
		margin-bottom: 16rpx;
	}

	.record-mark {
		width: 64rpx;
		height: 64rpx;
		border-radius: 8rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		margin-right: 20rpx;
	}

	.mark-in { background-color: rgba(62, 124, 89, 0.12); }
	.mark-out { background-color: rgba(194, 69, 45, 0.1); }

	.record-mark-text {
		font-size: 26rpx;
		font-weight: 700;
	}

	.mark-in .record-mark-text { color: #3E7C59; }
	.mark-out .record-mark-text { color: #C2452D; }

	.record-main {
		flex: 1;
		min-width: 0;
	}

	.record-name {
		font-size: 28rpx;
		font-weight: 600;
		color: #1B2740;
		overflow: hidden;
		text-overflow: ellipsis;
		white-space: nowrap;
		display: block;
	}

	.record-meta {
		display: flex;
		align-items: center;
		gap: 16rpx;
		margin-top: 8rpx;
	}

	.record-meta-text {
		font-size: 20rpx;
		color: #9A9484;
	}

	.pay-badge {
		display: flex;
		align-items: center;
		gap: 8rpx;
	}

	.pay-dot {
		width: 12rpx;
		height: 12rpx;
		border-radius: 3rpx;
	}

	.deduct {
		color: #2E4A7A;
	}

	.record-amount {
		font-size: 32rpx;
		font-weight: 700;
	}

	.amount-in { color: #3E7C59; }
	.amount-out { color: #C2452D; }

	.record-amount-wrap {
		display: flex;
		flex-direction: column;
		align-items: flex-end;
		flex-shrink: 0;
	}

	.record-amount-row {
		display: flex;
		align-items: center;
		gap: 12rpx;
	}

	.discount-badge {
		font-size: 20rpx;
		font-weight: 600;
		color: #C2452D;
		background-color: rgba(194, 69, 45, 0.08);
		padding: 2rpx 10rpx;
		border-radius: 6rpx;
	}

	.profit-text {
		font-size: 20rpx;
		font-weight: 600;
		color: #3E7C59;
		margin-top: 4rpx;
	}

	.empty {
		display: flex;
		flex-direction: column;
		align-items: center;
		padding: 100rpx 0;
	}

	.empty-title {
		font-size: 28rpx;
		color: #6B6558;
		margin-top: 24rpx;
	}

	.empty-desc {
		font-size: 22rpx;
		color: #9A9484;
		margin-top: 10rpx;
	}

	.list-tail {
		height: 180rpx;
	}
</style>
