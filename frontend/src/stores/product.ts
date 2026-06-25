import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  getProducts,
  getProductDetail,
  createProduct,
  updateProduct,
  deleteProduct,
  uploadProductImage,
  updateProductStatus,
} from '@/api/product'
import { getComments, createComment, deleteComment, toggleFavorite, toggleLike } from '@/api/interaction'

export const useProductStore = defineStore('product', () => {
  // 列表状态
  const products = ref<any[]>([])
  const total = ref(0)
  const loading = ref(false)
  const currentPage = ref(1)
  const pageSize = ref(20)

  // 详情状态
  const currentProduct = ref<any>(null)
  const detailLoading = ref(false)

  // 评论状态
  const comments = ref<any[]>([])
  const commentTotal = ref(0)
  const commentPage = ref(1)
  const commentsLoading = ref(false)

  /** 获取商品列表 */
  async function fetchProducts(params: Record<string, any> = {}) {
    loading.value = true
    try {
      const res = await getProducts({
        page: currentPage.value,
        page_size: pageSize.value,
        ...params,
      })
      products.value = res.data.items
      total.value = res.data.total
      currentPage.value = res.data.page
    } catch {
      // 错误已在拦截器处理
    } finally {
      loading.value = false
    }
  }

  /** 获取商品详情 */
  async function fetchProductDetail(productId: number) {
    detailLoading.value = true
    try {
      const res = await getProductDetail(productId)
      currentProduct.value = res.data
      return res.data
    } catch {
      currentProduct.value = null
      return null
    } finally {
      detailLoading.value = false
    }
  }

  /** 发布商品 */
  async function publishProduct(data: {
    title: string
    description: string
    price: number
    category: string
    condition: string
  }) {
    const res = await createProduct(data)
    return res.data
  }

  /** 编辑商品 */
  async function editProduct(productId: number, data: Record<string, any>) {
    const res = await updateProduct(productId, data)
    currentProduct.value = res.data
    return res.data
  }

  /** 删除商品 */
  async function removeProduct(productId: number) {
    await deleteProduct(productId)
    currentProduct.value = null
  }

  /** 上传图片 */
  async function uploadImage(productId: number, file: File) {
    const res = await uploadProductImage(productId, file)
    currentProduct.value = res.data
    return res.data
  }

  /** 变更状态 */
  async function changeStatus(productId: number, status: string) {
    const res = await updateProductStatus(productId, status)
    currentProduct.value = res.data
    return res.data
  }

  /** 获取评论列表 */
  async function fetchComments(productId: number, page = 1) {
    commentsLoading.value = true
    try {
      const res = await getComments(productId, { page, page_size: 20 })
      comments.value = res.data.items
      commentTotal.value = res.data.total
      commentPage.value = res.data.page
    } catch {
      comments.value = []
    } finally {
      commentsLoading.value = false
    }
  }

  /** 发表评论 */
  async function addComment(productId: number, content: string) {
    const res = await createComment(productId, content)
    comments.value.unshift(res.data)
    commentTotal.value++
    if (currentProduct.value) {
      currentProduct.value.comment_count = (currentProduct.value.comment_count || 0) + 1
    }
    return res.data
  }

  /** 删除评论 */
  async function removeComment(commentId: number) {
    await deleteComment(commentId)
    comments.value = comments.value.filter((c: any) => c.id !== commentId)
    commentTotal.value--
    if (currentProduct.value) {
      currentProduct.value.comment_count = Math.max(0, (currentProduct.value.comment_count || 0) - 1)
    }
  }

  /** 切换收藏 */
  async function toggleFavoriteAction(productId: number) {
    const res = await toggleFavorite(productId)
    // 更新详情页状态
    if (currentProduct.value && currentProduct.value.id === productId) {
      currentProduct.value.is_favorited = res.data.favorited
      const delta = res.data.favorited ? 1 : -1
      currentProduct.value.favorite_count = Math.max(0, (currentProduct.value.favorite_count || 0) + delta)
    }
    // 更新列表中的状态
    const idx = products.value.findIndex((p: any) => p.id === productId)
    if (idx >= 0) {
      products.value[idx].is_favorited = res.data.favorited
      const delta = res.data.favorited ? 1 : -1
      products.value[idx].favorite_count = Math.max(0, (products.value[idx].favorite_count || 0) + delta)
    }
    return res.data
  }

  /** 切换点赞 */
  async function toggleLikeAction(productId: number) {
    const res = await toggleLike(productId)
    if (currentProduct.value && currentProduct.value.id === productId) {
      currentProduct.value.is_liked = res.data.liked
      currentProduct.value.like_count = res.data.like_count
    }
    // Also update in products list
    const idx = products.value.findIndex((p: any) => p.id === productId)
    if (idx >= 0) {
      products.value[idx].is_liked = res.data.liked
      products.value[idx].like_count = res.data.like_count
    }
    return res.data
  }

  return {
    products,
    total,
    loading,
    currentPage,
    pageSize,
    currentProduct,
    detailLoading,
    fetchProducts,
    fetchProductDetail,
    publishProduct,
    editProduct,
    removeProduct,
    uploadImage,
    changeStatus,
    comments,
    commentTotal,
    commentPage,
    commentsLoading,
    fetchComments,
    addComment,
    removeComment,
    toggleFavorite: toggleFavoriteAction,
    toggleLike: toggleLikeAction,
  }
})
