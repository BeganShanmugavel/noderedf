export const toNum = (v) => Number(v || 0).toFixed(2)
export const toDateTime = (iso) => (iso ? new Date(iso).toLocaleString() : '-')
