<template>
	<view class="page">
		<scroll-view scroll-y class="form-scroll" :show-scrollbar="false" enhanced>
			<!-- 收支类型切换 -->
			<view class="type-switch">
				<view class="type-btn type-sale-active">
					<text class="type-text">销售记录</text>
				</view>
			</view>

			<!-- 销售日期 -->
			<view class="card field-card">
				<text class="label">销售日期</text>
				<uni-datetime-picker type="date" :value="form.sale_date" :border="false" @change="onDateChange">
					<view class="picker-line press">
						<text class="picker-text font-num">{{ form.sale_date }}</text>
						<uni-icons type="calendar" size="18" color="#9A9484"></uni-icons>
					</view>
				</uni-datetime-picker>
			</view>

			<!-- 关联商品 -->
			<view class="card field-card">
				<text class="label">关联商品</text>
				<view v-if="productLoading" class="picker-line">
					<text class="picker-text picker-dim">加载中...</text>
				</view>
				<picker v-else :range="productOptions" range-key="label" :value="productIndex" @change="onProductChange">
					<view class="picker-line press">
						<view class="picker-left">
							<view v-if="form.product_id && selectedProductColor" class="picker-swatch" :style="{ backgroundColor: selectedProductColor }"></view>
							<text class="picker-text" :class="{ 'picker-dim': !form.product_id }">{{ selectedProductLabel || '请选择商品' }}</text>
						</view>
						<uni-icons type="right" size="14" color="#9A9484"></uni-icons>
					</view>
				</picker>
				<text v-if="form.product_id" class="hint">保存后将自动扣减 1 件库存</text>
			</view>

			<!-- 金额区域 -->
			<view class="card amount-card">
				<!-- 销售金额 -->
				<view class="amount-section">
					<text class="amount-label">销售金额</text>
					<view class="amount-wrap">
						<text class="amount-symbol font-display">¥</text>
						<input
							class="amount-input font-display font-num amount-in"
							v-model="form.amount"
							type="digit"
							placeholder="0.00"
							placeholder-class="amount-ph"
							:focus="amountFocus"
						/>
					</view>
				</view>

				<view class="stitch-line"></view>

				<!-- 优惠金额 -->
				<view class="discount-section">
					<text class="field-label-sm">优惠金额</text>
					<view class="discount-row">
						<text v-if="!form.discount || Number(form.discount) === 0" class="discount-zero">无优惠</text>
						<view v-else class="discount-input-wrap">
							<text class="discount-symbol">- ¥</text>
							<input
								class="discount-input font-num"
								v-model="form.discount"
								type="digit"
								placeholder="0.00"
								placeholder-class="discount-ph"
							/>
						</view>
						<text v-if="!form.discount || Number(form.discount) === 0" class="discount-enter" @click="focusDiscount">点击输入</text>
						<text v-else class="discount-clear" @click="form.discount = ''">清除</text>
					</view>
				</view>

				<view class="stitch-line"></view>

				<!-- 利润 -->
				<view class="profit-section">
					<text class="field-label-sm">利润</text>
					<view class="profit-wrap">
						<text class="profit-hint">建议：</text>
						<text class="profit-value font-num">¥{{ suggestedProfit }}</text>
						<text class="profit-edit" @click="focusProfit">手动修改</text>
					</view>
					<input
						v-if="profitEditing"
						class="profit-input font-num"
						v-model="form.profit"
						type="digit"
						placeholder="请输入利润"
						placeholder-class="profit-ph"
						:focus="profitEditing"
						@blur="profitEditing = false"
					/>
				</view>
			</view>

			<!-- 支付方式 -->
			<view class="card field-card">
				<text class="label">支付方式</text>
				<view class="pay-grid">
					<view
						v-for="m in payMethods"
						:key="m.id"
						class="pay-cell press"
						:class="{ 'pay-active': form.payment_method === m.name }"
						@click="form.payment_method = m.name"
						@longpress="removePayMethod(m)"
					>
						<view class="pay-chip" :style="{ backgroundColor: m.color }">
							<text class="pay-chip-text">{{ m.name.charAt(0) }}</text>
						</view>
						<text class="pay-name">{{ m.name }}</text>
					</view>
					<view class="pay-cell press" @click="openPayPopup">
						<view class="pay-chip pay-chip-add">
							<uni-icons type="plus" size="20" color="#2E4A7A"></uni-icons>
						</view>
						<text class="pay-name" style="color: #2E4A7A;">自定义</text>
					</view>
				</view>
			</view>

			<!-- 订单号 -->
			<view class="card field-card">
				<text class="label">订单号</text>
				<input
					class="input"
					v-model="form.order_number"
					placeholder="选填，如：TB20260720001"
					placeholder-class="ph"
					maxlength="40"
				/>
			</view>

			<!-- 备注 -->
			<view class="card field-card">
				<text class="label">备注</text>
				<input
					class="input"
					v-model="form.note"
					placeholder="选填，如：售出 2 件 / 老顾客回购"
					placeholder-class="ph"
					maxlength="40"
				/>
			</view>
		</scroll-view>

		<!-- 保存 -->
		<view class="footer">
			<view class="save-btn press save-in" @click="save">
				<text class="save-text">{{ isEdit ? '保存修改' : '记录销售' }}</text>
			</view>
		</view>

		<!-- 自定义支付方式弹层 -->
		<uni-popup ref="payPopup" type="dialog">
			<uni-popup-dialog
				title="添加支付方式"
				placeholder="如：抖音月付、储值卡"
				confirm-text="添加"
				cancel-text="取消"
				@confirm="doAddPayMethod"
				@close="closePayPopup"
			></uni-popup-dialog>
		</uni-popup>
	</view>
</template>

<script>
	import {
		getState,
		addRecord,
		updateRecord,
		getRecord,
		addPayMethod,
		deletePayMethod,
		formatDate,
		loadStore
	} from '@/common/store.js'
	import { salesApi } from '@/common/api.js'

	export default {
		data() {
			return {
				isEdit: false,
				editId: '',
				amountFocus: true,
				productLoading: false,
				profitEditing: false,
				form: {
					sale_date: formatDate(new Date()),
					product_id: '',
					amount: '',
					discount: '',
					profit: '',
					payment_method: '微信支付',
					order_number: '',
					note: ''
				}
			}
		},
		computed: {
			payMethods() {
				return getState().payMethods
			},
			productOptions() {
				const products = getState().products
				return [{ id: '', label: '请选择商品', name: '', colorHex: '' }].concat(
					products.map(p => ({
						id: p.id,
						label: p.name + ' · ' + (p.color || ''),
						name: p.name,
						colorHex: p.colorHex || '',
						price: p.price || 0
					}))
				)
			},
			productIndex() {
				const idx = this.productOptions.findIndex(p => p.id === this.form.product_id)
				return idx > -1 ? idx : 0
			},
			selectedProductLabel() {
				const p = this.productOptions.find(p => p.id === this.form.product_id)
				return p ? p.label : '请选择商品'
			},
			selectedProductColor() {
				const p = this.productOptions.find(p => p.id === this.form.product_id)
				return p ? p.colorHex : ''
			},
			selectedProductPrice() {
				const p = this.productOptions.find(p => p.id === this.form.product_id)
				return p ? p.price : 0
			},
			suggestedProfit() {
				const amount = Number(this.form.amount) || 0
				const discount = Number(this.form.discount) || 0
				const costPrice = this.selectedProductPrice || 0
				const profit = amount - discount - costPrice
				return profit > 0 ? profit.toFixed(2) : '0.00'
			}
		},
		onLoad(options) {
			loadStore()

			if (options && options.id) {
				this.isEdit = true
				this.editId = options.id
				uni.setNavigationBarTitle({ title: '编辑记录' })
				this.fetchRecord(options.id)
			}
		},
		methods: {
			async fetchRecord(id) {
				try {
					const res = await salesApi.get(id)
					if (res && res.data) {
						const r = res.data
						this.form = {
							sale_date: r.sale_date || formatDate(new Date()),
							product_id: r.product_id || '',
							amount: r.amount != null ? String(r.amount) : '',
							discount: r.discount != null ? String(r.discount) : '',
							profit: r.profit != null ? String(r.profit) : '',
							payment_method: r.payment_method || '微信支付',
							order_number: r.order_number || '',
							note: r.note || ''
						}
						this.amountFocus = false
					}
				} catch (e) {
					const r = getRecord(id)
					if (r) {
						const p = r.productId ? getState().products.find(item => item.id === r.productId) : null
						this.form = {
							sale_date: r.date || formatDate(new Date()),
							product_id: r.productId || '',
							amount: String(r.amount || ''),
							discount: r.discount != null ? String(r.discount) : '',
							profit: r.profit != null ? String(r.profit) : '',
							payment_method: r.payMethod || '微信支付',
							order_number: r.order_number || '',
							note: r.note || ''
						}
						this.amountFocus = false
					}
				}
			},
			onDateChange(val) {
				this.form.sale_date = val
			},
			onProductChange(e) {
				const p = this.productOptions[Number(e.detail.value)]
				this.form.product_id = p.id || ''
			},
			focusDiscount() {
				this.form.discount = ''
			},
			focusProfit() {
				this.profitEditing = true
				if (!this.form.profit) {
					this.form.profit = this.suggestedProfit
				}
			},
			openPayPopup() {
				this.$refs.payPopup.open()
			},
			closePayPopup() {
				this.$refs.payPopup.close()
			},
			doAddPayMethod(val) {
				const result = addPayMethod(val)
				if (result === 'duplicate') {
					uni.showToast({ title: '该支付方式已存在', icon: 'none' })
				} else if (!result) {
					uni.showToast({ title: '请输入名称', icon: 'none' })
				} else {
					this.form.payment_method = result.name
					uni.showToast({ title: '已添加', icon: 'success' })
				}
			},
			removePayMethod(m) {
				const DEFAULTS = ['微信支付', '支付宝', '现金', '银行卡']
				if (DEFAULTS.includes(m.name)) {
					uni.showToast({ title: '默认支付方式不可删除', icon: 'none' })
					return
				}
				uni.showModal({
					title: '删除支付方式',
					content: `确定删除「${m.name}」吗？已有记录不受影响。`,
					confirmColor: '#C2452D',
					success: (res) => {
						if (res.confirm) {
							deletePayMethod(m.id)
							if (this.form.payment_method === m.name) this.form.payment_method = '微信支付'
						}
					}
				})
			},
			save() {
				const amount = Number(this.form.amount)
				if (!this.form.amount || isNaN(amount) || amount <= 0) {
					uni.showToast({ title: '请填写正确的销售金额', icon: 'none' })
					return
				}
				if (!this.form.product_id) {
					uni.showToast({ title: '请选择关联商品', icon: 'none' })
					return
				}
				if (!this.form.sale_date) {
					uni.showToast({ title: '请选择销售日期', icon: 'none' })
					return
				}
				if (!this.form.payment_method) {
					uni.showToast({ title: '请选择支付方式', icon: 'none' })
					return
				}

				const discount = Number(this.form.discount) || 0
				let profit = Number(this.form.profit)
				if (isNaN(profit) || this.form.profit === '') {
					profit = amount - discount - (this.selectedProductPrice || 0)
					if (profit < 0) profit = 0
				}

				const selectedProduct = getState().products.find(p => p.id === this.form.product_id)

				const data = {
					sale_date: this.form.sale_date,
					product_id: this.form.product_id,
					amount: amount,
					discount: discount,
					profit: profit,
					payment_method: this.form.payment_method,
					order_number: (this.form.order_number || '').trim(),
					note: (this.form.note || '').trim(),
					type: 'income',
					date: this.form.sale_date,
					productId: this.form.product_id,
					productName: selectedProduct ? selectedProduct.name : '',
					payMethod: this.form.payment_method
				}

				if (this.isEdit) {
					updateRecord(this.editId, data)
					uni.showToast({ title: '已保存修改', icon: 'success' })
				} else {
					addRecord(data)
					uni.showToast({ title: '记账成功', icon: 'success' })
				}
				setTimeout(() => uni.navigateBack(), 600)
			}
		}
	}
</script>

<style lang="scss" scoped>
	.page {
		display: flex;
		flex-direction: column;
		height: 100vh;
		background-color: #F7F4EF;
	}

	.form-scroll {
		flex: 1;
		padding: 24rpx;
		box-sizing: border-box;
	}

	/* 收支类型切换 */
	.type-switch {
		display: flex;
		background-color: #E3DED2;
		border-radius: 12rpx;
		padding: 8rpx;
		margin-bottom: 24rpx;
	}

	.type-btn {
		flex: 1;
		height: 80rpx;
		border-radius: 8rpx;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.type-sale-active {
		background-color: #3E7C59;
		box-shadow: 0 4rpx 12rpx rgba(62, 124, 89, 0.3);
	}

	.type-text {
		font-size: 30rpx;
		font-weight: 600;
		color: #F5F3EE;
		letter-spacing: 4rpx;
	}

	/* 卡片 */
	.card {
		background-color: #FFFFFF;
		border-radius: 16rpx;
		margin-bottom: 24rpx;
	}

	.field-card {
		padding: 28rpx;
	}

	.label {
		display: block;
		font-size: 24rpx;
		color: #9A9484;
		letter-spacing: 2rpx;
		margin-bottom: 20rpx;
	}

	.picker-line {
		display: flex;
		align-items: center;
		justify-content: space-between;
		height: 64rpx;
	}

	.picker-left {
		display: flex;
		align-items: center;
		gap: 16rpx;
	}

	.picker-swatch {
		width: 36rpx;
		height: 36rpx;
		border-radius: 6rpx;
		border: 1rpx solid rgba(27, 39, 64, 0.08);
	}

	.picker-text {
		font-size: 30rpx;
		color: #1A2744;
	}

	.picker-dim {
		color: #9A9484;
	}

	.hint {
		display: block;
		font-size: 20rpx;
		color: #2E4A7A;
		margin-top: 12rpx;
	}

	/* 金额区域 */
	.amount-card {
		padding: 32rpx 28rpx;
	}

	.amount-section {
		margin-bottom: 8rpx;
	}

	.amount-label {
		font-size: 22rpx;
		color: #9A9484;
		letter-spacing: 2rpx;
	}

	.amount-wrap {
		display: flex;
		align-items: baseline;
		margin-top: 12rpx;
	}

	.amount-symbol {
		font-size: 48rpx;
		color: #1A2744;
		margin-right: 12rpx;
	}

	.amount-input {
		flex: 1;
		font-size: 72rpx;
		font-weight: 700;
		height: 96rpx;
	}

	.amount-in {
		color: #3E7C59;
	}

	.amount-ph {
		color: #CFC9BB;
		font-size: 72rpx;
	}

	/* 优惠金额 */
	.discount-section {
		padding: 24rpx 0;
	}

	.field-label-sm {
		font-size: 22rpx;
		color: #9A9484;
		letter-spacing: 2rpx;
	}

	.discount-row {
		display: flex;
		align-items: center;
		margin-top: 16rpx;
	}

	.discount-zero {
		font-size: 28rpx;
		color: #9A9484;
	}

	.discount-enter {
		font-size: 24rpx;
		color: #2E4A7A;
		margin-left: 16rpx;
	}

	.discount-clear {
		font-size: 24rpx;
		color: #C2452D;
		margin-left: 16rpx;
	}

	.discount-input-wrap {
		display: flex;
		align-items: baseline;
	}

	.discount-symbol {
		font-size: 32rpx;
		color: #6B6558;
		margin-right: 8rpx;
	}

	.discount-input {
		font-size: 40rpx;
		font-weight: 600;
		color: #1A2744;
		width: 240rpx;
		height: 56rpx;
	}

	.discount-ph {
		color: #CFC9BB;
		font-size: 32rpx;
	}

	/* 利润 */
	.profit-section {
		padding: 24rpx 0 8rpx;
	}

	.profit-wrap {
		display: flex;
		align-items: center;
		margin-top: 16rpx;
	}

	.profit-hint {
		font-size: 22rpx;
		color: #9A9484;
	}

	.profit-value {
		font-size: 36rpx;
		font-weight: 600;
		color: #3E7C59;
	}

	.profit-edit {
		font-size: 24rpx;
		color: #2E4A7A;
		margin-left: 16rpx;
	}

	.profit-input {
		margin-top: 12rpx;
		font-size: 36rpx;
		font-weight: 600;
		color: #1A2744;
		height: 56rpx;
		border-bottom: 2rpx solid #3E7C59;
	}

	.profit-ph {
		color: #CFC9BB;
		font-size: 28rpx;
	}

	/* 输入 */
	.input {
		font-size: 30rpx;
		color: #1A2744;
		height: 64rpx;
	}

	.ph {
		color: #CFC9BB;
		font-size: 28rpx;
	}

	/* 支付方式 */
	.pay-grid {
		display: flex;
		flex-wrap: wrap;
		gap: 16rpx;
	}

	.pay-cell {
		display: flex;
		flex-direction: column;
		align-items: center;
		width: 120rpx;
		padding: 20rpx 0 16rpx;
		border-radius: 12rpx;
		background-color: #F0EDE5;
		border: 2rpx solid transparent;
		transition: border-color 0.15s ease, transform 0.15s ease;
	}

	.pay-active {
		border: 2rpx dashed #1A2744;
		background-color: #FFFFFF;
		transform: scale(1.04);
	}

	.pay-chip {
		width: 56rpx;
		height: 56rpx;
		border-radius: 8rpx;
		display: flex;
		align-items: center;
		justify-content: center;
	}

	.pay-chip-text {
		font-size: 26rpx;
		font-weight: 700;
		color: #FFFFFF;
	}

	.pay-chip-add {
		background-color: rgba(46, 74, 122, 0.12);
	}

	.pay-name {
		font-size: 20rpx;
		color: #6B6558;
		margin-top: 10rpx;
	}

	/* 分割线 */
	.stitch-line {
		height: 1rpx;
		background-color: rgba(27, 39, 64, 0.06);
	}

	/* 底部保存 */
	.footer {
		padding: 20rpx 24rpx calc(32rpx + env(safe-area-inset-bottom));
		background-color: #F7F4EF;
	}

	.save-btn {
		height: 96rpx;
		border-radius: 12rpx;
		display: flex;
		align-items: center;
		justify-content: center;
		transition: background-color 0.2s ease;
	}

	.save-in {
		background-color: #3E7C59;
		box-shadow: 0 8rpx 20rpx rgba(62, 124, 89, 0.3);
	}

	.save-text {
		font-size: 32rpx;
		font-weight: 600;
		color: #F5F3EE;
		letter-spacing: 4rpx;
	}
</style>
